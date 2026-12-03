
import json
import os
import tempfile
from pathlib import Path
from threading import RLock

from fastapi import Depends

from app.core.config import Settings, get_settings
from app.models.delivery import (
    ACTIVE_DELIVERY_STATUSES,
    Delivery,
)


# All repository instances in one server process share this lock.
delivery_lock = RLock()


class DeliveryRepository:
    """Reads and writes delivery records in JSON storage."""

    def __init__(self, settings: Settings):
        self._path = settings.deliveries_file

    def _load(self) -> list[Delivery]:
        if not self._path.exists():
            return []

        with self._path.open(encoding="utf-8") as file:
            rows = json.load(file)

        deliveries = [Delivery.model_validate(row) for row in rows]

        if len({delivery.id for delivery in deliveries}) != len(deliveries):
            raise ValueError("Duplicate delivery IDs")

        return deliveries

    def _save(self, deliveries: list[Delivery]) -> None:
        self._path.parent.mkdir(parents=True, exist_ok=True)

        temporary_path = None

        try:
            with tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                dir=self._path.parent,
                prefix=f".{self._path.name}.",
                delete=False,
            ) as temporary:
                temporary_path = Path(temporary.name)

                json.dump(
                    [
                        delivery.model_dump(mode="json")
                        for delivery in deliveries
                    ],
                    temporary,
                    indent=2,
                )
                temporary.write("\n")

            os.replace(temporary_path, self._path)

        finally:
            if temporary_path is not None:
                temporary_path.unlink(missing_ok=True)

    def list_all(self) -> list[Delivery]:
        with delivery_lock:
            return self._load()

    def get(self, delivery_id: int) -> Delivery | None:
        with delivery_lock:
            return next(
                (
                    delivery
                    for delivery in self._load()
                    if delivery.id == delivery_id
                ),
                None,
            )

    def get_by_order(self, order_id: int) -> Delivery | None:
        with delivery_lock:
            return next(
                (
                    delivery
                    for delivery in self._load()
                    if delivery.order_id == order_id
                ),
                None,
            )

    def list_for_driver(self, driver_id: int) -> list[Delivery]:
        with delivery_lock:
            return [
                delivery
                for delivery in self._load()
                if delivery.driver_id == driver_id
            ]

    def create(self, delivery: Delivery) -> Delivery:
        with delivery_lock:
            deliveries = self._load()

            # Prevent duplicate active deliveries for the same order.
            active_exists = any(
                existing.order_id == delivery.order_id
                and existing.status in ACTIVE_DELIVERY_STATUSES
                for existing in deliveries
            )

            if active_exists:
                raise ValueError(
                    "An active delivery already exists for this order"
                )

            next_id = max(
                (existing.id for existing in deliveries),
                default=0,
            ) + 1

            new_delivery = delivery.model_copy(
                update={"id": next_id}
            )

            deliveries.append(new_delivery)
            self._save(deliveries)

            return new_delivery

    def save(self, delivery: Delivery) -> None:
        with delivery_lock:
            deliveries = self._load()

            if not any(
                existing.id == delivery.id
                for existing in deliveries
            ):
                raise ValueError("Delivery not found")

            # An order cannot have multiple active deliveries.
            active_exists = any(
                existing.id != delivery.id
                and existing.order_id == delivery.order_id
                and existing.status in ACTIVE_DELIVERY_STATUSES
                for existing in deliveries
            )

            if (
                delivery.status in ACTIVE_DELIVERY_STATUSES
                and active_exists
            ):
                raise ValueError(
                    "An active delivery already exists for this order"
                )

            updated = [
                delivery if existing.id == delivery.id else existing
                for existing in deliveries
            ]

            self._save(updated)


def get_delivery_repository(
    settings: Settings = Depends(get_settings),
) -> DeliveryRepository:
    return DeliveryRepository(settings)
