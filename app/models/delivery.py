from datetime import datetime, timezone
from typing import Literal, get_args

from pydantic import BaseModel, ConfigDict, Field, model_validator


DeliveryStatus = Literal[
    "pending",
    "assigned",
    "picked_up",
    "in_transit",
    "delivered",
    "cancelled",
]

DELIVERY_STATUSES: tuple[str, ...] = get_args(DeliveryStatus)

ACTIVE_DELIVERY_STATUSES = frozenset({
    "pending",
    "assigned",
    "picked_up",
    "in_transit",
})


class Delivery(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: int = Field(ge=0)
    order_id: int = Field(gt=0)
    driver_id: int | None = Field(default=None, gt=0)

    status: DeliveryStatus = "pending"

    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    updated_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    @model_validator(mode="after")
    def check_driver_assignment(self):
        if self.status in {
            "assigned",
            "picked_up",
            "in_transit",
            "delivered",
        } and self.driver_id is None:
            raise ValueError(
                f"A driver must be assigned before delivery can be {self.status}"
            )

        return self

class DeliveryResponse(Delivery):
    """Delivery details enriched with the order's checkout snapshots."""

    restaurant_name: str | None = None
    delivery_address: str | None = None
