from pydantic import BaseModel, Field

from app.models.order import OrderStatus


class RestaurantRevenue(BaseModel):
    restaurant_id: int
    restaurant_name: str
    revenue: float = Field(ge=0)


class OrderStatusCount(BaseModel):
    status: OrderStatus
    count: int = Field(ge=0)


class MostOrderedItem(BaseModel):
    item_id: int
    item_name: str
    quantity_ordered: int = Field(ge=0)
