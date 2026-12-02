
from datetime import datetime, timezone

import pytest

from app.core.config import Settings
from app.models.customer import Customer
from app.models.delivery import Delivery
from app.models.order import Order
from app.models.restaurant import Restaurant
from app.repositories.customer_repository import CustomerRepository
from app.repositories.delivery_repository import DeliveryRepository
from app.repositories.order_repository import OrderRepository
from app.repositories.restaurant_repository import RestaurantRepository
from app.services.delivery_service import DeliveryService
from app.services.exceptions import (
    BusinessRuleError,
    ForbiddenError,
    NotFoundError,
    OrderNotFoundError,
)
from app.services.restaurant_services import RestaurantService


@pytest.fixture
def delivery_context(tmp_path):
    settings = Settings(data_dir=tmp_path)

    settings.deliveries_file.write_text("[]", encoding="utf-8")
    settings.orders_file.write_text("[]", encoding="utf-8")
    settings.customers_file.write_text("[]", encoding="utf-8")

    settings.restaurants_file.write_text(
        """
        [
            {
                "id": 1,
                "name": "Test Restaurant",
                "cuisine": "Other",
                "address": "123 Test Street",
                "rating": 4.5,
                "owner_id": 2
            },
            {
                "id": 2,
                "name": "Other Restaurant",
                "cuisine": "Other",
                "address": "456 Other Street",
                "rating": 4.0,
                "owner_id": 999
            }
        ]
        """,
        encoding="utf-8",
    )

    settings.menus_file.write_text("[]", encoding="utf-8")

    delivery_repo = DeliveryRepository(settings)
    order_repo = OrderRepository(settings)
    customer_repo = CustomerRepository(settings)
    restaurant_repo = RestaurantRepository(settings)
    restaurant_service = RestaurantService(restaurant_repo)

    service = DeliveryService(
        delivery_repo,
        order_repo,
        customer_repo,
        restaurant_service,
    )

    admin = Customer(
        id=1,
        name="Admin",
        email="admin@test.com",
        password_hash="hash",
        address="Admin Address",
        role="admin",
    )

    owner = Customer(
        id=2,
        name="Owner",
        email="owner@test.com",
        password_hash="hash",
        address="Owner Address",
        role="owner",
    )

    driver = Customer(
        id=3,
        name="Driver",
        email="driver@test.com",
        password_hash="hash",
        address="Driver Address",
        role="driver",
    )

    other_driver = Customer(
        id=4,
        name="Other Driver",
        email="otherdriver@test.com",
        password_hash="hash",
        address="Other Address",
        role="driver",
    )

    customer = Customer(
        id=5,
        name="Customer",
        email="customer@test.com",
        password_hash="hash",
        address="Customer Address",
        role="customer",
    )

    for account in [admin, owner, driver, other_driver, customer]:
        customer_repo.create(account)

    def make_order(order_id=1, status="ready", restaurant_id=1):
        return Order(
            id=order_id,
            customer_id=5,
            restaurant_id=restaurant_id,
            restaurant_name="Test Restaurant",
            delivery_address="Customer Address",
            lines=[
                {
                    "item_id": 1,
                    "name": "Test Item",
                    "quantity": 1,
                    "unit_price": 10.0,
                    "line_total": 10.0,
                }
            ],
            total=10.0,
            status=status,
            created_at=datetime.now(timezone.utc),
        )

    return {
        "service": service,
        "delivery_repo": delivery_repo,
        "order_repo": order_repo,
        "customer_repo": customer_repo,
        "admin": admin,
        "owner": owner,
        "driver": driver,
        "other_driver": other_driver,
        "customer": customer,
        "make_order": make_order,
    }


def test_owner_can_create_delivery_for_own_ready_order(delivery_context):
    context = delivery_context
    context["order_repo"].create(context["make_order"]())

    delivery = context["service"].create_delivery(
        1,
        context["owner"],
    )

    assert delivery.id == 1
    assert delivery.order_id == 1
    assert delivery.status == "pending"
    assert delivery.driver_id is None


def test_admin_can_create_delivery(delivery_context):
    context = delivery_context
    context["order_repo"].create(context["make_order"]())

    delivery = context["service"].create_delivery(
        1,
        context["admin"],
    )

    assert delivery.status == "pending"


def test_customer_cannot_create_delivery(delivery_context):
    context = delivery_context
    context["order_repo"].create(context["make_order"]())

    with pytest.raises(ForbiddenError):
        context["service"].create_delivery(
            1,
            context["customer"],
        )


def test_driver_cannot_create_delivery(delivery_context):
    context = delivery_context
    context["order_repo"].create(context["make_order"]())

    with pytest.raises(ForbiddenError):
        context["service"].create_delivery(
            1,
            context["driver"],
        )


def test_delivery_requires_ready_order(delivery_context):
    context = delivery_context
    context["order_repo"].create(
        context["make_order"](status="preparing")
    )

    with pytest.raises(BusinessRuleError):
        context["service"].create_delivery(
            1,
            context["owner"],
        )


def test_only_one_active_delivery_per_order(delivery_context):
    context = delivery_context
    context["order_repo"].create(context["make_order"]())

    context["service"].create_delivery(1, context["owner"])

    with pytest.raises(BusinessRuleError):
        context["service"].create_delivery(1, context["owner"])


def test_owner_cannot_create_delivery_for_another_restaurant(
    delivery_context,
):
    context = delivery_context
    context["order_repo"].create(
        context["make_order"](restaurant_id=2)
    )

    with pytest.raises(ForbiddenError):
        context["service"].create_delivery(
            1,
            context["owner"],
        )


def test_unknown_order_raises_not_found(delivery_context):
    with pytest.raises(OrderNotFoundError):
        delivery_context["service"].create_delivery(
            99,
            delivery_context["admin"],
        )


def test_admin_can_assign_driver(delivery_context):
    context = delivery_context
    context["order_repo"].create(context["make_order"]())
    delivery = context["service"].create_delivery(
        1,
        context["owner"],
    )

    updated = context["service"].assign_driver(
        delivery.id,
        context["driver"].id,
        context["admin"],
    )

    assert updated.driver_id == context["driver"].id
    assert updated.status == "assigned"


def test_owner_cannot_assign_driver(delivery_context):
    context = delivery_context
    context["order_repo"].create(context["make_order"]())
    delivery = context["service"].create_delivery(
        1,
        context["owner"],
    )

    with pytest.raises(ForbiddenError):
        context["service"].assign_driver(
            delivery.id,
            context["driver"].id,
            context["owner"],
        )


def test_cannot_assign_customer_as_driver(delivery_context):
    context = delivery_context
    context["order_repo"].create(context["make_order"]())
    delivery = context["service"].create_delivery(
        1,
        context["owner"],
    )

    with pytest.raises(BusinessRuleError):
        context["service"].assign_driver(
            delivery.id,
            context["customer"].id,
            context["admin"],
        )


def test_cannot_assign_nonexistent_driver(delivery_context):
    context = delivery_context
    context["order_repo"].create(context["make_order"]())
    delivery = context["service"].create_delivery(
        1,
        context["owner"],
    )

    with pytest.raises(BusinessRuleError):
        context["service"].assign_driver(
            delivery.id,
            999,
            context["admin"],
        )


def test_driver_can_only_see_own_deliveries(delivery_context):
    context = delivery_context
    context["order_repo"].create(context["make_order"]())

    delivery = context["service"].create_delivery(
        1,
        context["owner"],
    )
    context["service"].assign_driver(
        delivery.id,
        context["driver"].id,
        context["admin"],
    )

    results = context["service"].list_deliveries(
        context["driver"]
    )

    assert len(results) == 1
    assert results[0].driver_id == context["driver"].id


def test_customer_cannot_view_deliveries(delivery_context):
    with pytest.raises(ForbiddenError):
        delivery_context["service"].list_deliveries(
            delivery_context["customer"]
        )


def test_driver_cannot_update_another_drivers_delivery(
    delivery_context,
):
    context = delivery_context
    context["order_repo"].create(context["make_order"]())

    delivery = context["service"].create_delivery(
        1,
        context["owner"],
    )
    context["service"].assign_driver(
        delivery.id,
        context["driver"].id,
        context["admin"],
    )

    with pytest.raises(ForbiddenError):
        context["service"].update_progress(
            delivery.id,
            "picked_up",
            context["other_driver"],
        )


def test_picking_up_delivery_moves_order_to_out_for_delivery(
    delivery_context,
):
    context = delivery_context
    context["order_repo"].create(context["make_order"]())

    delivery = context["service"].create_delivery(
        1,
        context["owner"],
    )
    context["service"].assign_driver(
        delivery.id,
        context["driver"].id,
        context["admin"],
    )

    updated = context["service"].update_progress(
        delivery.id,
        "picked_up",
        context["driver"],
    )

    assert updated.status == "picked_up"
    assert context["order_repo"].get(1).status == "out_for_delivery"


def test_delivery_can_move_to_in_transit(delivery_context):
    context = delivery_context
    context["order_repo"].create(context["make_order"]())

    delivery = context["service"].create_delivery(
        1,
        context["owner"],
    )
    context["service"].assign_driver(
        delivery.id,
        context["driver"].id,
        context["admin"],
    )
    context["service"].update_progress(
        delivery.id,
        "picked_up",
        context["driver"],
    )

    updated = context["service"].update_progress(
        delivery.id,
        "in_transit",
        context["driver"],
    )

    assert updated.status == "in_transit"


def test_completing_delivery_marks_order_delivered(delivery_context):
    context = delivery_context
    context["order_repo"].create(context["make_order"]())

    delivery = context["service"].create_delivery(
        1,
        context["owner"],
    )
    context["service"].assign_driver(
        delivery.id,
        context["driver"].id,
        context["admin"],
    )
    context["service"].update_progress(
        delivery.id,
        "picked_up",
        context["driver"],
    )
    context["service"].update_progress(
        delivery.id,
        "in_transit",
        context["driver"],
    )

    updated = context["service"].update_progress(
        delivery.id,
        "delivered",
        context["driver"],
    )

    assert updated.status == "delivered"
    assert context["order_repo"].get(1).status == "delivered"


def test_invalid_delivery_transition_is_rejected(delivery_context):
    context = delivery_context
    context["order_repo"].create(context["make_order"]())

    delivery = context["service"].create_delivery(
        1,
        context["owner"],
    )

    with pytest.raises(BusinessRuleError):
        context["service"].update_progress(
            delivery.id,
            "delivered",
            context["admin"],
        )


def test_unknown_delivery_raises_not_found(delivery_context):
    with pytest.raises(NotFoundError):
        delivery_context["service"].get_delivery(999)
