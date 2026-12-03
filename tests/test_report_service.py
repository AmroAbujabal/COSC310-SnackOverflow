import json

from app.core.config import Settings
from app.models.order import ORDER_STATUSES
from app.repositories.restaurant_repository import RestaurantRepository
from app.services.report_service import ReportService


def restaurant_repo(tmp_path, restaurants):
    (tmp_path / "restaurants.json").write_text(json.dumps(restaurants), encoding="utf-8")
    return RestaurantRepository(Settings(data_dir=tmp_path))


def order_row(order_id, restaurant_id, total, status):
    return {
        "id": order_id,
        "customer_id": order_id,
        "restaurant_id": restaurant_id,
        "lines": [
            {
                "item_id": 1,
                "name": "Meal",
                "unit_price": total,
                "quantity": 1,
                "line_total": total,
            }
        ],
        "total": total,
        "status": status,
        "created_at": "2026-11-18T12:00:00Z",
    }


def test_revenue_by_restaurant_counts_only_delivered_orders(order_repo, tmp_path):
    restaurants = restaurant_repo(
        tmp_path,
        [
            {"id": 1, "name": "Pretty Pizza", "cuisine": "Italian", "address": "A", "rating": 4.5},
            {"id": 2, "name": "Swift Sushi", "cuisine": "Japanese", "address": "B", "rating": 4.2},
        ],
    )
    orders_path = tmp_path / "orders.json"
    orders = [
        {
            "id": 1, "customer_id": 1, "restaurant_id": 2, "lines": [
                {"item_id": 1, "name": "Meal", "unit_price": 12.35, "quantity": 1, "line_total": 12.35}
            ], "total": 12.35, "status": "delivered", "created_at": "2026-11-18T12:00:00Z",
        },
        {
            "id": 2, "customer_id": 2, "restaurant_id": 2, "lines": [
                {"item_id": 1, "name": "Meal", "unit_price": 99.99, "quantity": 1, "line_total": 99.99}
            ], "total": 99.99, "status": "cancelled", "created_at": "2026-11-18T12:05:00Z",
        },
        {
            "id": 3, "customer_id": 3, "restaurant_id": 2, "lines": [
                {"item_id": 1, "name": "Meal", "unit_price": 10.10, "quantity": 1, "line_total": 10.10}
            ], "total": 10.10, "status": "placed", "created_at": "2026-11-18T12:10:00Z",
        },
        {
            "id": 4, "customer_id": 4, "restaurant_id": 1, "lines": [
                {"item_id": 1, "name": "Meal", "unit_price": 5.25, "quantity": 2, "line_total": 10.50}
            ], "total": 10.50, "status": "delivered", "created_at": "2026-11-18T12:15:00Z",
        },
        {
            "id": 5, "customer_id": 5, "restaurant_id": 2, "lines": [
                {"item_id": 1, "name": "Meal", "unit_price": 4.20, "quantity": 1, "line_total": 4.20}
            ], "total": 4.20, "status": "delivered", "created_at": "2026-11-18T12:20:00Z",
        },
    ]
    original = json.dumps(orders)
    orders_path.write_text(original, encoding="utf-8")

    result = ReportService(order_repo).revenue_by_restaurant(restaurants)

    assert [row.model_dump() for row in result] == [
        {"restaurant_id": 2, "restaurant_name": "Swift Sushi", "revenue": 16.55},
        {"restaurant_id": 1, "restaurant_name": "Pretty Pizza", "revenue": 10.5},
    ]
    assert orders_path.read_text(encoding="utf-8") == original


def test_revenue_by_restaurant_breaks_ties_by_name(order_repo, tmp_path):
    restaurants = restaurant_repo(
        tmp_path,
        [
            {"id": 1, "name": "Zulu Cafe", "cuisine": "Cafe", "address": "A", "rating": 4.5},
            {"id": 2, "name": "Alpha Cafe", "cuisine": "Cafe", "address": "B", "rating": 4.2},
        ],
    )
    (tmp_path / "orders.json").write_text(
        json.dumps(
            [
                order_row(1, 1, 20, "delivered"),
                order_row(2, 2, 20, "delivered"),
            ]
        ),
        encoding="utf-8",
    )

    result = ReportService(order_repo).revenue_by_restaurant(restaurants)

    assert [row.restaurant_name for row in result] == ["Alpha Cafe", "Zulu Cafe"]


def test_empty_orders_return_empty_revenue_and_zero_counts(order_repo, tmp_path):
    orders_path = tmp_path / "orders.json"
    orders_path.write_text("[]", encoding="utf-8")

    service = ReportService(order_repo)
    restaurants = restaurant_repo(tmp_path, [])

    assert service.revenue_by_restaurant(restaurants) == []
    assert [row.model_dump() for row in service.order_counts_by_status()] == [
        {"status": status, "count": 0} for status in ORDER_STATUSES
    ]


def test_order_counts_by_status(order_repo, tmp_path):
    (tmp_path / "orders.json").write_text(
        json.dumps(
            [
                order_row(1, 1, 20, "delivered"),
                order_row(2, 1, 20, "delivered"),
                order_row(3, 1, 20, "cancelled"),
            ]
        ),
        encoding="utf-8",
    )

    result = ReportService(order_repo).order_counts_by_status()

    assert [row.model_dump() for row in result] == [
        {"status": status, "count": count}
        for status, count in [
            ("placed", 0),
            ("accepted", 0),
            ("preparing", 0),
            ("ready", 0),
            ("out_for_delivery", 0),
            ("delivered", 2),
            ("cancelled", 1),
        ]
    ]
