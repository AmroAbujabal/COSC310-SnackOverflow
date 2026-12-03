
import json
from datetime import datetime, timezone

import pytest

from app.dependencies.auth import get_current_user
from app.main import app
from app.models.customer import Customer


LINE = {
    "item_id": 1,
    "name": "Butter Chicken",
    "unit_price": 10.0,
    "quantity": 1,
    "line_total": 10.0,
}

ORDERS = [
    {
        "id": 1,
        "customer_id": 2,
        "restaurant_id": 1,
        "restaurant_name": "Pretty Pizza",
        "delivery_address": "123 Test Street",
        "lines": [LINE],
        "total": 10.0,
        "status": "ready",
        "created_at": "2026-12-01T12:00:00Z",
    },
    {
        "id": 2,
        "customer_id": 2,
        "restaurant_id": 2,
        "restaurant_name": "Swift Sushi",
        "delivery_address": "456 Test Street",
        "lines": [LINE],
        "total": 10.0,
        "status": "ready",
        "created_at": "2026-12-01T12:05:00Z",
    },
    {
        "id": 3,
        "customer_id": 2,
        "restaurant_id": 1,
        "restaurant_name": "Pretty Pizza",
        "delivery_address": "789 Test Street",
        "lines": [LINE],
        "total": 10.0,
        "status": "placed",
        "created_at": "2026-12-01T12:10:00Z",
    },
]

USERS = [
    {
        "id": 1,
        "name": "Test Owner",
        "email": "owner@example.com",
        "password_hash": "not-used",
        "address": "1 Owner Street",
        "role": "owner",
        "is_active": True,
    },
    {
        "id": 2,
        "name": "Test Customer",
        "email": "customer@example.com",
        "password_hash": "not-used",
        "address": "2 Customer Street",
        "role": "customer",
        "is_active": True,
    },
    {
        "id": 3,
        "name": "Test Driver",
        "email": "driver@example.com",
        "password_hash": "not-used",
        "address": "3 Driver Street",
        "role": "driver",
        "is_active": True,
    },
    {
        "id": 4,
        "name": "Other Driver",
        "email": "otherdriver@example.com",
        "password_hash": "not-used",
        "address": "4 Driver Street",
        "role": "driver",
        "is_active": True,
    },
    {
        "id": 9,
        "name": "Test Admin",
        "email": "admin@example.com",
        "password_hash": "not-used",
        "address": "9 Admin Street",
        "role": "admin",
        "is_active": True,
    },
]


@pytest.fixture
def delivery_client(client, data_dir):
    """Prepare isolated data for delivery route tests."""

    (data_dir / "orders.json").write_text(
        json.dumps(ORDERS),
        encoding="utf-8",
    )

    (data_dir / "deliveries.json").write_text(
        "[]",
        encoding="utf-8",
    )

    (data_dir / "customers.json").write_text(
        json.dumps(USERS),
        encoding="utf-8",
    )

    restaurants = [
        {
            "id": 1,
            "name": "Pretty Pizza",
            "cuisine": "Italian",
            "address": "294 Orchid Street",
            "rating": 4.5,
            "owner_id": 1,
        },
        {
            "id": 2,
            "name": "Swift Sushi",
            "cuisine": "Japanese",
            "address": "789 Daisy Road",
            "rating": 4.2,
            "owner_id": 99,
        },
    ]

    (data_dir / "restaurants.json").write_text(
        json.dumps(restaurants),
        encoding="utf-8",
    )

    return client


def log_in_as(user_id, role="customer"):
    """Override authentication for a particular test user."""

    user = Customer(
        id=user_id,
        name="Test User",
        email=f"user{user_id}@example.com",
        password_hash="not-used",
        address="1 Test Street",
        role=role,
    )

    app.dependency_overrides[get_current_user] = lambda: user


def create_delivery_as_admin(client, order_id=1):
    log_in_as(9, role="admin")
    return client.post(
        "/deliveries",
        json={"order_id": order_id},
    )


def assign_driver_as_admin(client, delivery_id, driver_id=3):
    log_in_as(9, role="admin")
    return client.post(
        f"/deliveries/{delivery_id}/assign",
        json={"driver_id": driver_id},
    )


def test_owner_creates_delivery_for_own_restaurant(delivery_client):
    log_in_as(1, role="owner")

    response = delivery_client.post(
        "/deliveries",
        json={"order_id": 1},
    )

    assert response.status_code == 201
    assert response.json()["order_id"] == 1
    assert response.json()["status"] == "pending"
    assert response.json()["driver_id"] is None
    assert response.json()["restaurant_name"] == "Pretty Pizza"
    assert response.json()["delivery_address"] == "123 Test Street"


def test_admin_creates_delivery(delivery_client):
    response = create_delivery_as_admin(delivery_client)

    assert response.status_code == 201
    assert response.json()["order_id"] == 1
    assert response.json()["restaurant_name"] == "Pretty Pizza"
    assert response.json()["delivery_address"] == "123 Test Street"


def test_owner_cannot_create_delivery_for_another_restaurant(delivery_client):
    log_in_as(1, role="owner")

    response = delivery_client.post(
        "/deliveries",
        json={"order_id": 2},
    )

    assert response.status_code == 403


@pytest.mark.parametrize(
    "user_id, role",
    [
        (2, "customer"),
        (3, "driver"),
    ],
)
def test_customer_and_driver_cannot_create_delivery(
    delivery_client,
    user_id,
    role,
):
    log_in_as(user_id, role=role)

    response = delivery_client.post(
        "/deliveries",
        json={"order_id": 1},
    )

    assert response.status_code == 403


def test_delivery_requires_ready_order(delivery_client):
    log_in_as(9, role="admin")

    response = delivery_client.post(
        "/deliveries",
        json={"order_id": 3},
    )

    assert response.status_code == 409


def test_unknown_order_returns_404(delivery_client):
    log_in_as(9, role="admin")

    response = delivery_client.post(
        "/deliveries",
        json={"order_id": 99},
    )

    assert response.status_code == 404


def test_only_one_active_delivery_per_order(delivery_client):
    first = create_delivery_as_admin(delivery_client)
    assert first.status_code == 201

    second = create_delivery_as_admin(delivery_client)
    assert second.status_code == 409


def test_only_admin_can_assign_driver(delivery_client):
    delivery = create_delivery_as_admin(delivery_client)
    delivery_id = delivery.json()["id"]

    log_in_as(1, role="owner")

    response = delivery_client.post(
        f"/deliveries/{delivery_id}/assign",
        json={"driver_id": 3},
    )

    assert response.status_code == 403


def test_admin_assigns_driver(delivery_client):
    delivery = create_delivery_as_admin(delivery_client)
    delivery_id = delivery.json()["id"]

    response = assign_driver_as_admin(
        delivery_client,
        delivery_id,
        driver_id=3,
    )

    assert response.status_code == 200
    assert response.json()["driver_id"] == 3
    assert response.json()["status"] == "assigned"


def test_cannot_assign_customer_as_driver(delivery_client):
    delivery = create_delivery_as_admin(delivery_client)
    delivery_id = delivery.json()["id"]

    response = assign_driver_as_admin(
        delivery_client,
        delivery_id,
        driver_id=2,
    )

    assert response.status_code == 409


def test_driver_lists_only_assigned_deliveries(delivery_client):
    first = create_delivery_as_admin(delivery_client)
    second = create_delivery_as_admin(delivery_client, order_id=2)

    assign_driver_as_admin(
        delivery_client,
        first.json()["id"],
        driver_id=3,
    )
    assign_driver_as_admin(
        delivery_client,
        second.json()["id"],
        driver_id=4,
    )

    log_in_as(3, role="driver")

    response = delivery_client.get("/deliveries")

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["driver_id"] == 3


def test_customer_cannot_list_deliveries(delivery_client):
    log_in_as(2, role="customer")

    response = delivery_client.get("/deliveries")

    assert response.status_code == 403


def test_driver_cannot_update_another_drivers_delivery(delivery_client):
    delivery = create_delivery_as_admin(delivery_client)
    delivery_id = delivery.json()["id"]

    assign_driver_as_admin(
        delivery_client,
        delivery_id,
        driver_id=3,
    )

    log_in_as(4, role="driver")

    response = delivery_client.patch(
        f"/deliveries/{delivery_id}/progress",
        json={"status": "picked_up"},
    )

    assert response.status_code == 403


def test_pickup_moves_order_to_out_for_delivery(delivery_client):
    delivery = create_delivery_as_admin(delivery_client)
    delivery_id = delivery.json()["id"]

    assign_driver_as_admin(
        delivery_client,
        delivery_id,
        driver_id=3,
    )

    log_in_as(3, role="driver")

    response = delivery_client.patch(
        f"/deliveries/{delivery_id}/progress",
        json={"status": "picked_up"},
    )

    assert response.status_code == 200
    assert response.json()["status"] == "picked_up"

    # Verify through the API as an admin.
    log_in_as(9, role="admin")
    order_response = delivery_client.get("/orders/1")

    assert order_response.status_code == 200
    assert order_response.json()["status"] == "out_for_delivery"


def test_completing_delivery_marks_order_delivered(delivery_client):
    delivery = create_delivery_as_admin(delivery_client)
    delivery_id = delivery.json()["id"]

    assign_driver_as_admin(
        delivery_client,
        delivery_id,
        driver_id=3,
    )

    log_in_as(3, role="driver")

    for next_status in ("picked_up", "in_transit", "delivered"):
        response = delivery_client.patch(
            f"/deliveries/{delivery_id}/progress",
            json={"status": next_status},
        )
        assert response.status_code == 200
        assert response.json()["status"] == next_status

    log_in_as(9, role="admin")

    order_response = delivery_client.get("/orders/1")

    assert order_response.status_code == 200
    assert order_response.json()["status"] == "delivered"


def test_invalid_delivery_progress_returns_409(delivery_client):
    delivery = create_delivery_as_admin(delivery_client)
    delivery_id = delivery.json()["id"]

    log_in_as(9, role="admin")

    response = delivery_client.patch(
        f"/deliveries/{delivery_id}/progress",
        json={"status": "delivered"},
    )

    assert response.status_code == 409


@pytest.mark.parametrize(
    "method, path, body",
    [
        ("POST", "/deliveries", {"order_id": 1}),
        ("POST", "/deliveries/1/assign", {"driver_id": 3}),
        ("GET", "/deliveries", None),
        ("PATCH", "/deliveries/1/progress", {"status": "picked_up"}),
    ],
)
def test_delivery_routes_require_authentication(
    delivery_client,
    method,
    path,
    body,
):
    response = delivery_client.request(
        method,
        path,
        json=body,
    )

    assert response.status_code == 401

def test_driver_can_see_delivery_destination(delivery_client):
    delivery = create_delivery_as_admin(delivery_client)
    delivery_id = delivery.json()["id"]

    assigned = assign_driver_as_admin(delivery_client, delivery_id)
    assert assigned.status_code == 200

    log_in_as(3, role="driver")

    response = delivery_client.get("/deliveries")

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["restaurant_name"] == "Pretty Pizza"
    assert response.json()[0]["delivery_address"] == "123 Test Street"

def test_assigned_driver_cannot_cancel_delivery(delivery_client):
    delivery = create_delivery_as_admin(delivery_client)
    delivery_id = delivery.json()["id"]

    assigned = assign_driver_as_admin(delivery_client, delivery_id)
    assert assigned.status_code == 200

    log_in_as(3, role="driver")

    response = delivery_client.patch(
        f"/deliveries/{delivery_id}/progress",
        json={"status": "cancelled"},
    )

    assert response.status_code == 403
