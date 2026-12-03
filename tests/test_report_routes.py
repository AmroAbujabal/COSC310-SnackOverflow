import json

from app.dependencies.auth import get_current_user
from app.main import app
from app.models.customer import Customer


def log_in_as(user_id, role):
    user = Customer(
        id=user_id,
        name="User",
        email=f"u{user_id}@example.com",
        password_hash="hash",
        address="1 Test St",
        role=role,
    )
    app.dependency_overrides[get_current_user] = lambda: user


def test_admin_gets_revenue_report_from_delivered_orders(client, data_dir):
    orders = [
        {
            "id": 1, "customer_id": 1, "restaurant_id": 1, "lines": [
                {"item_id": 1, "name": "Meal", "unit_price": 20.25, "quantity": 1, "line_total": 20.25}
            ], "total": 20.25, "status": "delivered", "created_at": "2026-11-18T12:00:00Z",
        },
        {
            "id": 2, "customer_id": 2, "restaurant_id": 1, "lines": [
                {"item_id": 1, "name": "Meal", "unit_price": 100.00, "quantity": 1, "line_total": 100.00}
            ], "total": 100.00, "status": "cancelled", "created_at": "2026-11-18T12:05:00Z",
        },
    ]
    path = data_dir / "orders.json"
    original = json.dumps(orders)
    path.write_text(original, encoding="utf-8")
    log_in_as(9, "admin")

    response = client.get("/reports/revenue-by-restaurant")

    assert response.status_code == 200
    assert response.json() == [
        {"restaurant_id": 1, "restaurant_name": "Pretty Pizza", "revenue": 20.25}
    ]
    assert path.read_text(encoding="utf-8") == original


def test_admin_gets_zero_order_counts_for_empty_data(client, data_dir):
    (data_dir / "orders.json").write_text("[]", encoding="utf-8")
    log_in_as(9, "admin")

    response = client.get("/reports/order-counts-by-status")

    assert response.status_code == 200
    assert response.json()
    assert all(row["count"] == 0 for row in response.json())


def test_admin_gets_empty_most_ordered_items_for_empty_data(client, data_dir):
    (data_dir / "orders.json").write_text("[]", encoding="utf-8")
    log_in_as(9, "admin")

    response = client.get("/reports/most-ordered-items")

    assert response.status_code == 200
    assert response.json() == []


def test_admin_gets_most_ordered_items_excluding_cancelled_orders(client, data_dir):
    orders = [
        {
            "id": 1, "customer_id": 1, "restaurant_id": 1, "lines": [
                {"item_id": 1, "name": "Apple Tart", "unit_price": 5, "quantity": 2, "line_total": 10},
                {"item_id": 2, "name": "Zesty Ziti", "unit_price": 12, "quantity": 1, "line_total": 12},
            ], "total": 22, "status": "delivered", "created_at": "2026-11-18T12:00:00Z",
        },
        {
            "id": 2, "customer_id": 2, "restaurant_id": 1, "lines": [
                {"item_id": 1, "name": "Apple Tart", "unit_price": 5, "quantity": 1, "line_total": 5},
            ], "total": 5, "status": "placed", "created_at": "2026-11-18T12:05:00Z",
        },
        {
            "id": 3, "customer_id": 3, "restaurant_id": 1, "lines": [
                {"item_id": 2, "name": "Zesty Ziti", "unit_price": 12, "quantity": 8, "line_total": 96},
            ], "total": 96, "status": "cancelled", "created_at": "2026-11-18T12:10:00Z",
        },
    ]
    (data_dir / "orders.json").write_text(json.dumps(orders), encoding="utf-8")
    log_in_as(9, "admin")

    response = client.get("/reports/most-ordered-items")

    assert response.status_code == 200
    assert response.json() == [
        {"item_id": 1, "item_name": "Apple Tart", "quantity_ordered": 3},
        {"item_id": 2, "item_name": "Zesty Ziti", "quantity_ordered": 1},
    ]


def test_reports_require_admin(client):
    log_in_as(1, "owner")

    for endpoint in (
        "/reports/revenue-by-restaurant",
        "/reports/order-counts-by-status",
        "/reports/most-ordered-items",
    ):
        assert client.get(endpoint).status_code == 403


def test_reports_require_authentication(client):
    for endpoint in (
        "/reports/revenue-by-restaurant",
        "/reports/order-counts-by-status",
        "/reports/most-ordered-items",
    ):
        assert client.get(endpoint).status_code == 401
