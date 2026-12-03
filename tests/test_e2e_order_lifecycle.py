import json
import shutil
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.core.config import Settings, get_settings
from app.main import app

# M3 end-to-end: one order's whole life over HTTP, on a copy of the real seed data,
# acted out by every role with the seeded demo accounts. Nothing is made by hand.

SEED_DATA = Path(__file__).resolve().parent.parent / "data"
DEMO_PASSWORDS = {
    "owner@snackoverflow.demo": "OwnerDemo2026!",
    "admin@snackoverflow.demo": "AdminDemo2026!",
    "driver@snackoverflow.demo": "DriverDemo2026!",
}
CUSTOMER_ADDRESS = "42 Lakeshore Road"


@pytest.fixture
def data_dir(tmp_path):
    for seed_file in SEED_DATA.glob("*.json"):
        shutil.copy(seed_file, tmp_path)
    return tmp_path


@pytest.fixture
def client(data_dir):
    app.dependency_overrides[get_settings] = lambda: Settings(data_dir=data_dir)
    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.clear()


def log_in(client, email, password=None):
    password = password or DEMO_PASSWORDS[email]
    response = client.post("/auth/login", data=dict(username=email, password=password))
    assert response.status_code == 200, response.text
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


def new_customer(client, email):
    password = "correct-horse-battery"
    response = client.post("/auth/register", json=dict(
        name="Casey", email=email, password=password, address=CUSTOMER_ADDRESS))
    assert response.status_code == 201, response.text
    return log_in(client, email, password)


def place_order(client, customer):
    """Put the first orderable item of the first restaurant in the cart and check out."""
    restaurant = client.get("/restaurants").json()[0]
    item = client.get(f"/restaurants/{restaurant['id']}/menu/items").json()[0]
    response = client.post("/cart/items", headers=customer, json=dict(
        restaurant_id=restaurant["id"], item_id=item["item_id"], quantity=2))
    assert response.status_code == 200, response.text
    response = client.post("/checkout", headers=customer)
    assert response.status_code == 201, response.text
    return response.json(), restaurant


def get_ok(client, url, headers):
    response = client.get(url, headers=headers)
    assert response.status_code == 200, response.text
    return response.json()


def order_status(client, customer, order_id):
    return get_ok(client, f"/orders/{order_id}", customer)["status"]


def test_order_goes_from_checkout_to_delivered_through_every_role(client, data_dir):
    customer = new_customer(client, "casey@example.com")
    owner = log_in(client, "owner@snackoverflow.demo")
    admin = log_in(client, "admin@snackoverflow.demo")
    driver = log_in(client, "driver@snackoverflow.demo")

    # Customer checks out: the order starts as placed and keeps its snapshots.
    order, restaurant = place_order(client, customer)
    assert order["status"] == "placed"
    assert order["restaurant_name"] == restaurant["name"]
    assert order["delivery_address"] == CUSTOMER_ADDRESS

    # The owner finds it in the restaurant's orders and moves it on, one step at a time.
    restaurant_orders = get_ok(client, f"/restaurants/{restaurant['id']}/orders", owner)
    assert order["id"] in [o["id"] for o in restaurant_orders]
    # Skipping a step is refused, and the status endpoint never accepts out_for_delivery
    # (only delivery sets it).
    assert client.patch(f"/orders/{order['id']}/status", headers=owner,
                        json={"status": "ready"}).status_code == 409
    assert client.patch(f"/orders/{order['id']}/status", headers=owner,
                        json={"status": "out_for_delivery"}).status_code == 422
    for status in ["accepted", "preparing", "ready"]:
        response = client.patch(f"/orders/{order['id']}/status", headers=owner, json={"status": status})
        assert response.status_code == 200, response.text
        assert order_status(client, customer, order["id"]) == status
        if status == "preparing":
            # Once the kitchen has started, the customer can no longer cancel.
            assert client.post(f"/orders/{order['id']}/cancel", headers=customer).status_code == 409

    # The owner hands it to delivery; the admin assigns the demo driver.
    response = client.post("/deliveries", headers=owner, json={"order_id": order["id"]})
    assert response.status_code == 201, response.text
    delivery_id = response.json()["id"]
    driver_id = get_ok(client, "/customers/me", driver)["id"]
    response = client.post(f"/deliveries/{delivery_id}/assign", headers=admin, json={"driver_id": driver_id})
    assert response.status_code == 200, response.text

    # The driver sees where to pick up and where to go, and cannot cancel.
    [assigned] = [d for d in get_ok(client, "/deliveries", driver) if d["id"] == delivery_id]
    assert assigned["restaurant_name"] == restaurant["name"]
    assert assigned["delivery_address"] == CUSTOMER_ADDRESS
    assert client.patch(f"/deliveries/{delivery_id}/progress", headers=driver,
                        json={"status": "cancelled"}).status_code == 403

    # Delivery progress moves the order; the customer watches it happen.
    for delivery_status, expected_order_status in [
        ("picked_up", "out_for_delivery"),
        ("in_transit", "out_for_delivery"),
        ("delivered", "delivered"),
    ]:
        response = client.patch(f"/deliveries/{delivery_id}/progress", headers=driver,
                                json={"status": delivery_status})
        assert response.status_code == 200, response.text
        assert order_status(client, customer, order["id"]) == expected_order_status

    # Delivered is final for everyone, on the order side and the delivery side.
    assert client.patch(f"/orders/{order['id']}/status", headers=owner,
                        json={"status": "cancelled"}).status_code == 409
    assert client.post(f"/orders/{order['id']}/cancel", headers=admin).status_code == 409
    for delivery_status in ["delivered", "cancelled"]:
        assert client.patch(f"/deliveries/{delivery_id}/progress", headers=admin,
                            json={"status": delivery_status}).status_code == 409
    assert order_status(client, customer, order["id"]) == "delivered"

    # The finished order is on disk, so it outlives the server process.
    [saved] = [o for o in json.loads((data_dir / "orders.json").read_text()) if o["id"] == order["id"]]
    assert saved["status"] == "delivered"
    assert saved["delivery_address"] == CUSTOMER_ADDRESS


def test_cancelled_order_cannot_be_accepted_or_sent_for_delivery(client):
    customer = new_customer(client, "casey@example.com")
    owner = log_in(client, "owner@snackoverflow.demo")
    order, restaurant = place_order(client, customer)

    response = client.post(f"/orders/{order['id']}/cancel", headers=customer)
    assert response.status_code == 200, response.text
    assert response.json()["status"] == "cancelled"

    # Nobody can bring it back or send it out.
    assert client.patch(f"/orders/{order['id']}/status", headers=owner,
                        json={"status": "accepted"}).status_code == 409
    assert client.post("/deliveries", headers=owner, json={"order_id": order["id"]}).status_code == 409

    # The owner still sees it, as cancelled.
    restaurant_orders = get_ok(client, f"/restaurants/{restaurant['id']}/orders", owner)
    assert {o["id"]: o["status"] for o in restaurant_orders}[order["id"]] == "cancelled"
