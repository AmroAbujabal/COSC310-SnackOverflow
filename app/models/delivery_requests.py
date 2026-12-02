from pydantic import BaseModel, ConfigDict, Field

from app.models.delivery import DeliveryStatus


class DeliveryCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    order_id: int = Field(gt=0)


class DeliveryAssignDriver(BaseModel):
    model_config = ConfigDict(extra="forbid")

    driver_id: int = Field(gt=0)


class DeliveryProgressUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    status: DeliveryStatus
