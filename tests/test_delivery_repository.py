
import json
from datetime import datetime, timezone

import pytest

from app.core.config import Settings
from app.models.delivery import Delivery
from app.repositories.delivery_repository import DeliveryRepository


@pytest.fixture
def delivery_repo(tmp_path):
    (tmp_path / "deliveries.json").write_text(
        "[]",
        encoding="utf-8",
    )
    return DeliveryRepository(Settings(data_dir=tmp_path))


def make_delivery(**overrides):
    fields = {
        "id": 0,
        "order_id": 10,
        "driver_id": None,
        "status": "pending",
        "created_at": datetime.now(timezone.utc),
        "updated_at": datetime.now(timezone.utc),
    }
    return Delivery(**(fields | overrides))


def test_create_delivery_assigns_id(delivery_repo):
    delivery = delivery_repo.create(make_delivery())

    assert delivery.id == 1
    assert delivery.order_id == 10


def test_create_multiple_deliveries_assigns_incrementing_ids(delivery_repo):
    first = delivery_repo.create(make_delivery(order_id=10))
    second = delivery_repo.create(make_delivery(order_id=11))

    assert first.id == 1
    assert second.id == 2


def test_get_delivery(delivery_repo):
    created = delivery_repo.create(make_delivery())

    result = delivery_repo.get(created.id)

    assert result == created


def test_get_unknown_delivery_returns_none(delivery_repo):
    assert delivery_repo.get(999) is None


def test_get_by_order(delivery_repo):
    created = delivery_repo.create(make_delivery())

    result = delivery_repo.get_by_order(10)

    assert result == created


def test_list_all_deliveries(delivery_repo):
    delivery_repo.create(make_delivery(order_id=10))
    delivery_repo.create(make_delivery(order_id=11))

    assert len(delivery_repo.list_all()) == 2


def test_list_deliveries_for_driver(delivery_repo):
    delivery_repo.create(
        make_delivery(
            order_id=10,
            driver_id=3,
            status="assigned",
        )
    )
    delivery_repo.create(
        make_delivery(
            order_id=11,
            driver_id=4,
            status="assigned",
        )
    )

    results = delivery_repo.list_for_driver(3)

    assert len(results) == 1
    assert results[0].driver_id == 3


def test_cannot_create_two_active_deliveries_for_same_order(
    delivery_repo,
):
    delivery_repo.create(make_delivery(order_id=10))

    with pytest.raises(ValueError, match="active delivery"):
        delivery_repo.create(make_delivery(order_id=10))


def test_can_create_new_delivery_after_previous_is_cancelled(
    delivery_repo,
):
    first = delivery_repo.create(make_delivery(order_id=10))

    cancelled = first.model_copy(
        update={"status": "cancelled"}
    )
    delivery_repo.save(cancelled)

    second = delivery_repo.create(make_delivery(order_id=10))

    assert second.id == 2
    assert second.order_id == 10


def test_save_updates_delivery(delivery_repo):
    created = delivery_repo.create(make_delivery())

    updated = created.model_copy(
        update={
            "driver_id": 3,
            "status": "assigned",
        }
    )

    delivery_repo.save(updated)

    result = delivery_repo.get(created.id)

    assert result.status == "assigned"
    assert result.driver_id == 3


def test_save_unknown_delivery_raises_error(delivery_repo):
    with pytest.raises(ValueError, match="Delivery not found"):
        delivery_repo.save(make_delivery(id=999))


def test_delivery_is_persisted_to_json(delivery_repo):
    created = delivery_repo.create(make_delivery())

    with delivery_repo._path.open(encoding="utf-8") as file:
        records = json.load(file)

    assert len(records) == 1
    assert records[0]["id"] == created.id
    assert records[0]["order_id"] == 10


def test_repository_handles_missing_delivery_file(tmp_path):
    repo = DeliveryRepository(Settings(data_dir=tmp_path))

    assert repo.list_all() == []
