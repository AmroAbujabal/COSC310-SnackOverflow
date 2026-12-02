
from datetime import datetime, timezone

from app.models.customer import Customer
from app.models.delivery import (
    ACTIVE_DELIVERY_STATUSES,
    Delivery,
    DeliveryResponse,
    DeliveryStatus,
)
from app.repositories.customer_repository import CustomerRepository
from app.repositories.delivery_repository import (
    DeliveryRepository,
    delivery_lock,
)
from app.repositories.order_repository import OrderRepository, order_lock
from app.services.exceptions import (
    BusinessRuleError,
    ForbiddenError,
    NotFoundError,
    OrderNotFoundError,
)
from app.services.order_service import OrderService, check_transition
from app.services.restaurant_services import RestaurantService


class DeliveryService:
    def __init__(
        self,
        delivery_repo: DeliveryRepository,
        order_repo: OrderRepository,
        customer_repo: CustomerRepository,
        restaurant_service: RestaurantService,
    ):
        self._delivery_repo = delivery_repo
        self._order_repo = order_repo
        self._customer_repo = customer_repo
        self._restaurant_service = restaurant_service
        self._order_service = OrderService(order_repo)

    def get_delivery(self, delivery_id: int) -> Delivery:
        delivery = self._delivery_repo.get(delivery_id)

        if delivery is None:
            raise NotFoundError(f"Delivery {delivery_id} not found")

        return delivery

    def _get_order(self, order_id: int):
        order = self._order_repo.get(order_id)

        if order is None:
            raise OrderNotFoundError(order_id)

        return order

    def _to_response(self, delivery: Delivery) -> DeliveryResponse:
        """Add the restaurant and destination snapshots from the order."""
        order = self._get_order(delivery.order_id)

        return DeliveryResponse(
            **delivery.model_dump(),
            restaurant_name=order.restaurant_name,
            delivery_address=order.delivery_address,
        )

    def _ensure_driver_access(
        self,
        delivery: Delivery,
        user: Customer,
    ) -> None:
        if user.role == "admin":
            return

        if user.role != "driver" or delivery.driver_id != user.id:
            raise ForbiddenError(
                "You do not have permission to access this delivery"
            )

    def create_delivery(
        self,
        order_id: int,
        user: Customer,
    ) -> DeliveryResponse:
        """Create a delivery for a ready order.

        Admins can create deliveries for any restaurant.
        Owners can create deliveries for their own restaurants.
        """
        if user.role not in {"admin", "owner"}:
            raise ForbiddenError(
                "Only restaurant owners and admins can create deliveries"
            )

        order = self._get_order(order_id)

        self._restaurant_service.ensure_owner_access(
            order.restaurant_id,
            user,
        )

        if order.status != "ready":
            raise BusinessRuleError(
                "A delivery can only be created for a ready order"
            )

        with order_lock:
            with delivery_lock:
                active_exists = any(
                    delivery.order_id == order_id
                    and delivery.status in ACTIVE_DELIVERY_STATUSES
                    for delivery in self._delivery_repo.list_all()
                )

                if active_exists:
                    raise BusinessRuleError(
                        "An active delivery already exists for this order"
                    )

                delivery = Delivery(
                    id=0,
                    order_id=order_id,
                    driver_id=None,
                    status="pending",
                )

                try:
                    created = self._delivery_repo.create(delivery)
                except ValueError as exc:
                    raise BusinessRuleError(str(exc)) from exc

        return self._to_response(created)

    def assign_driver(
        self,
        delivery_id: int,
        driver_id: int,
        user: Customer,
    ) -> DeliveryResponse:
        """Only admins can assign an active driver account."""
        if user.role != "admin":
            raise ForbiddenError("Only admins can assign drivers")

        # Use the same lock order as update_progress.
        with order_lock:
            with delivery_lock:
                delivery = self.get_delivery(delivery_id)

                if delivery.status != "pending":
                    raise BusinessRuleError(
                        "A driver can only be assigned to a pending delivery"
                    )

                driver = self._customer_repo.get(driver_id)

                if (
                    driver is None
                    or driver.role != "driver"
                    or not driver.is_active
                ):
                    raise BusinessRuleError(
                        "The selected account is not an active driver"
                    )

                updated = delivery.model_copy(
                    update={
                        "driver_id": driver_id,
                        "status": "assigned",
                        "updated_at": datetime.now(timezone.utc),
                    }
                )

                try:
                    self._delivery_repo.save(updated)
                except ValueError as exc:
                    raise BusinessRuleError(str(exc)) from exc

        return self._to_response(updated)

    def list_deliveries(
        self,
        user: Customer,
    ) -> list[DeliveryResponse]:
        """Admins see all; drivers see their assignments; owners see their orders."""
        if user.role == "admin":
            deliveries = self._delivery_repo.list_all()

        elif user.role == "driver":
            deliveries = self._delivery_repo.list_for_driver(user.id)

        elif user.role == "owner":
            owned_restaurant_ids = {
                restaurant.id
                for restaurant in self._restaurant_service.list_restaurants()
                if restaurant.owner_id == user.id
            }

            owned_order_ids = {
                order.id
                for order in self._order_repo.list_all()
                if order.restaurant_id in owned_restaurant_ids
            }

            deliveries = [
                delivery
                for delivery in self._delivery_repo.list_all()
                if delivery.order_id in owned_order_ids
            ]

        else:
            raise ForbiddenError(
                "You do not have permission to view deliveries"
            )

        return [
            self._to_response(delivery)
            for delivery in deliveries
        ]

    def update_progress(
        self,
        delivery_id: int,
        new_status: DeliveryStatus,
        user: Customer,
    ) -> DeliveryResponse:
        """Advance delivery progress and synchronize its order status."""
        allowed_transitions: dict[str, set[str]] = {
            "pending": {"cancelled"},
            "assigned": {"picked_up", "cancelled"},
            "picked_up": {"in_transit"},
            "in_transit": {"delivered"},
            "delivered": set(),
            "cancelled": set(),
        }

        with order_lock:
            with delivery_lock:
                delivery = self.get_delivery(delivery_id)
                self._ensure_driver_access(delivery, user)

                if new_status not in allowed_transitions[delivery.status]:
                    raise BusinessRuleError(
                        f"A delivery cannot move from "
                        f"{delivery.status} to {new_status}"
                    )

                # Drivers may progress their own deliveries, but cancellation
                # is an administrative action.
                if new_status == "cancelled" and user.role != "admin":
                    raise ForbiddenError(
                        "Only admins can cancel deliveries"
                    )

                order = self._get_order(delivery.order_id)

                # Check the order lifecycle before changing either record.
                if new_status == "picked_up":
                    check_transition(order.status, "out_for_delivery")

                elif new_status == "delivered":
                    check_transition(order.status, "delivered")

                elif new_status == "cancelled" and order.status != "ready":
                    raise BusinessRuleError(
                        "A delivery can only be cancelled while its order is ready"
                    )

                updated = delivery.model_copy(
                    update={
                        "status": new_status,
                        "updated_at": datetime.now(timezone.utc),
                    }
                )

                try:
                    self._delivery_repo.save(updated)
                except ValueError as exc:
                    raise BusinessRuleError(str(exc)) from exc

                # The order transition was validated above while order_lock
                # is held, so another order update cannot invalidate it here.
                if new_status == "picked_up":
                    self._order_service.change_status(
                        order.id,
                        "out_for_delivery",
                    )

                elif new_status == "delivered":
                    self._order_service.change_status(
                        order.id,
                        "delivered",
                    )

        return self._to_response(updated)
