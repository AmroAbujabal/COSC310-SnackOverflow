
from datetime import datetime, timezone

import pytest
from pydantic import ValidationError

from app.models.delivery import (
    ACTIVE_DELIVERY_STATUSES,
    DELIVERY_STATUSES,
    Delivery,
)


def make_delivery(**overrides):
    fields = {
        "id": 1,
        "order_id": 10,
        "driver_id": None,
        "status": "pending",
        "created_at": datetime.now(timezone.utc),
        "updated_at": datetime.now(timezone.utc),
    }

    return Delivery(**(fields | overrides))


def test_delivery_defaults_to_pending():
    delivery = make_delivery()

    assert delivery.status == "pending"
    assert delivery.driver_id is None


def test_delivery_can_be_created_without_driver():
    delivery = make_delivery()

    assert delivery.driver_id is None


def test_delivery_accepts_assigned_driver():
    delivery = make_delivery(
        driver_id=3,
        status="assigned",
    )

    assert delivery.driver_id == 3
    assert delivery.status == "assigned"


@pytest.mark.parametrize(
    "status",
    ["assigned", "picked_up", "in_transit", "delivered"],
)
def test_driver_is_required_for_driver_dependent_statuses(status):
    with pytest.raises(ValidationError):
        make_delivery(status=status)


@pytest.mark.parametrize("status", DELIVERY_STATUSES)
def test_all_delivery_statuses_are_valid(status):
    driver_id = None if status in {"pending", "cancelled"} else 3

    delivery = make_delivery(
        status=status,
        driver_id=driver_id,
    )

    assert delivery.status == status


def test_unknown_delivery_status_is_rejected():
    with pytest.raises(ValidationError):
        make_delivery(status="lost")


def test_active_statuses_exclude_terminal_statuses():
    assert ACTIVE_DELIVERY_STATUSES == {
        "pending",
        "assigned",
        "picked_up",
        "in_transit",
    }


def test_delivery_requires_positive_order_id():
    with pytest.raises(ValidationError):
        make_delivery(order_id=0)


def test_delivery_rejects_extra_fields():
    with pytest.raises(ValidationError):
        make_delivery(unexpected_field="invalid")
