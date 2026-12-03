from fastapi import APIRouter, Depends

from app.dependencies.auth import require_role
from app.models.customer import Customer
from app.models.error import ErrorResponse
from app.models.report import MostOrderedItem, OrderStatusCount, RestaurantRevenue
from app.repositories.order_repository import OrderRepository, get_order_repository
from app.repositories.restaurant_repository import (
    RestaurantRepository,
    get_restaurant_repository,
)
from app.services.report_service import ReportService

router = APIRouter()


@router.get(
    "/reports/revenue-by-restaurant",
    response_model=list[RestaurantRevenue],
    summary="Get delivered revenue by restaurant",
    description=(
        "Admin only. Revenue is calculated from delivered orders only; all other statuses "
        "are excluded. Results are ordered by revenue descending, then restaurant name "
        "ascending."
    ),
    responses={
        401: {"model": ErrorResponse},
        403: {"model": ErrorResponse},
    },
)
def revenue_by_restaurant(
    _: Customer = Depends(require_role("admin")),
    orders: OrderRepository = Depends(get_order_repository),
    restaurants: RestaurantRepository = Depends(get_restaurant_repository),
):
    return ReportService(orders).revenue_by_restaurant(restaurants)


@router.get(
    "/reports/order-counts-by-status",
    response_model=list[OrderStatusCount],
    summary="Get order counts by status",
    description=(
        "Admin only. Includes every order status; statuses with no orders have a count "
        "of 0."
    ),
    responses={
        401: {"model": ErrorResponse},
        403: {"model": ErrorResponse},
    },
)
def order_counts_by_status(
    _: Customer = Depends(require_role("admin")),
    orders: OrderRepository = Depends(get_order_repository),
):
    return ReportService(orders).order_counts_by_status()


@router.get(
    "/reports/most-ordered-items",
    response_model=list[MostOrderedItem],
    summary="Get most-ordered menu items",
    description=(
        "Admin only. Quantities are summed across non-cancelled orders; results are "
        "ordered by quantity descending, then item name ascending."
    ),
    responses={
        401: {"model": ErrorResponse},
        403: {"model": ErrorResponse},
    },
)
def most_ordered_items(
    _: Customer = Depends(require_role("admin")),
    orders: OrderRepository = Depends(get_order_repository),
):
    return ReportService(orders).most_ordered_items()
