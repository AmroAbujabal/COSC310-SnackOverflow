
from fastapi import APIRouter, Depends, Path, status

from app.dependencies.auth import require_role
from app.models.customer import Customer
from app.models.delivery import DeliveryResponse
from app.models.delivery_requests import (
    DeliveryAssignDriver,
    DeliveryCreate,
    DeliveryProgressUpdate,
)
from app.models.error import ErrorResponse
from app.repositories.customer_repository import (
    CustomerRepository,
    get_customer_repository,
)
from app.repositories.delivery_repository import (
    DeliveryRepository,
    get_delivery_repository,
)
from app.repositories.order_repository import (
    OrderRepository,
    get_order_repository,
)
from app.repositories.restaurant_repository import (
    RestaurantRepository,
    get_restaurant_repository,
)
from app.services.delivery_service import DeliveryService
from app.services.restaurant_services import RestaurantService


router = APIRouter()


def get_delivery_service(
    deliveries: DeliveryRepository = Depends(get_delivery_repository),
    orders: OrderRepository = Depends(get_order_repository),
    customers: CustomerRepository = Depends(get_customer_repository),
    restaurants: RestaurantRepository = Depends(get_restaurant_repository),
) -> DeliveryService:
    return DeliveryService(
        deliveries,
        orders,
        customers,
        RestaurantService(restaurants),
    )


@router.post(
    "/deliveries",
    response_model=DeliveryResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a delivery",
    description=(
        "Creates a delivery for a ready order. Available to admins "
        "and owners of the restaurant associated with the order."
    ),
    responses={
        401: {"model": ErrorResponse},
        403: {"model": ErrorResponse},
        404: {"model": ErrorResponse},
        409: {"model": ErrorResponse},
    },
)
def create_delivery(
    body: DeliveryCreate,
    user: Customer = Depends(require_role("owner", "admin")),
    service: DeliveryService = Depends(get_delivery_service),
):
    return service.create_delivery(body.order_id, user)


@router.post(
    "/deliveries/{delivery_id}/assign",
    response_model=DeliveryResponse,
    summary="Assign a driver",
    description="Assigns an active driver to a pending delivery. Admins only.",
    responses={
        401: {"model": ErrorResponse},
        403: {"model": ErrorResponse},
        404: {"model": ErrorResponse},
        409: {"model": ErrorResponse},
    },
)
def assign_driver(
    body: DeliveryAssignDriver,
    delivery_id: int = Path(..., description="The delivery's id"),
    user: Customer = Depends(require_role("admin")),
    service: DeliveryService = Depends(get_delivery_service),
):
    return service.assign_driver(delivery_id, body.driver_id, user)


@router.get(
    "/deliveries",
    response_model=list[DeliveryResponse],
    summary="List deliveries",
    description=(
        "Admins see all deliveries, owners see deliveries for their restaurants, "
        "and drivers see only deliveries assigned to them. Responses include "
        "the restaurant name and delivery address."
    ),
    responses={
        401: {"model": ErrorResponse},
        403: {"model": ErrorResponse},
    },
)
def list_deliveries(
    user: Customer = Depends(require_role("admin", "owner", "driver")),
    service: DeliveryService = Depends(get_delivery_service),
):
    return service.list_deliveries(user)


@router.patch(
    "/deliveries/{delivery_id}/progress",
    response_model=DeliveryResponse,
    summary="Update delivery progress",
    description=(
        "Admins and the assigned driver can update delivery progress. "
        "Only admins can cancel a delivery. Completing a delivery also "
        "marks the associated order as delivered."
    ),
    responses={
        401: {"model": ErrorResponse},
        403: {"model": ErrorResponse},
        404: {"model": ErrorResponse},
        409: {"model": ErrorResponse},
    },
)
def update_delivery_progress(
    body: DeliveryProgressUpdate,
    delivery_id: int = Path(..., description="The delivery's id"),
    user: Customer = Depends(require_role("admin", "driver")),
    service: DeliveryService = Depends(get_delivery_service),
):
    return service.update_progress(delivery_id, body.status, user)
