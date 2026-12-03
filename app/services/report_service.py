from decimal import Decimal

from app.models.order import ORDER_STATUSES
from app.models.report import MostOrderedItem, OrderStatusCount, RestaurantRevenue
from app.repositories.order_repository import OrderRepository
from app.repositories.restaurant_repository import RestaurantRepository


class ReportService:
    def __init__(self, orders: OrderRepository):
        self._orders = orders

    def revenue_by_restaurant(
        self, restaurants: RestaurantRepository
    ) -> list[RestaurantRevenue]:
        totals: dict[int, Decimal] = {}
        names: dict[int, str] = {}
        restaurant_names = {
            restaurant.id: restaurant.name for restaurant in restaurants.list_all()
        }

        for order in self._orders.list_all():
            if order.status == "delivered":
                totals[order.restaurant_id] = (
                    totals.get(order.restaurant_id, Decimal("0"))
                    + Decimal(str(order.total))
                )
                name = restaurant_names.get(order.restaurant_id) or order.restaurant_name
                if name is None:
                    raise ValueError(
                        f"Restaurant {order.restaurant_id} has no name for the revenue report"
                    )
                names[order.restaurant_id] = name

        return [
            RestaurantRevenue(
                restaurant_id=restaurant_id,
                restaurant_name=names[restaurant_id],
                revenue=float(totals[restaurant_id]),
            )
            for restaurant_id in sorted(
                totals,
                key=lambda item: (
                    -totals[item],
                    names[item].casefold(),
                    names[item],
                    item,
                ),
            )
        ]

    def order_counts_by_status(self) -> list[OrderStatusCount]:
        counts = {status: 0 for status in ORDER_STATUSES}
        for order in self._orders.list_all():
            counts[order.status] += 1

        return [
            OrderStatusCount(status=status, count=counts[status])
            for status in ORDER_STATUSES
        ]

    def most_ordered_items(self) -> list[MostOrderedItem]:
        quantities: dict[int, int] = {}
        names: dict[int, str] = {}

        for order in self._orders.list_all():
            if order.status == "cancelled":
                continue
            for line in order.lines:
                quantities[line.item_id] = (
                    quantities.get(line.item_id, 0) + line.quantity
                )
                names.setdefault(line.item_id, line.name)

        return [
            MostOrderedItem(
                item_id=item_id,
                item_name=names[item_id],
                quantity_ordered=quantities[item_id],
            )
            for item_id in sorted(
                quantities,
                key=lambda item_id: (
                    -quantities[item_id],
                    names[item_id].casefold(),
                    names[item_id],
                    item_id,
                ),
            )
        ]
