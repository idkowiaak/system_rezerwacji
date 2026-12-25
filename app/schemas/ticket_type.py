from decimal import Decimal
from pydantic import BaseModel, Field,ConfigDict,computed_field
from typing import Optional

class TicketTypeCreate(BaseModel):
    name: str = Field(min_length=2)
    price: Decimal = Field(ge=0)
    total_quantity: int = Field(gt=0)

class TicketTypeUpdate(BaseModel):
    name: Optional[str] = None
    price: Optional[Decimal] = None
    total_quantity: Optional[int] = None
    is_active: Optional[bool] = None

class TicketTypeRead(BaseModel):
    id: int
    event_id: int
    name: str
    price: Decimal
    total_quantity: int
    sold_quantity: int
    is_active: bool
    model_config = ConfigDict(from_attributes=True)
    @computed_field
    @property
    def available_quantity(self) -> int:
        return self.total_quantity - self.sold_quantity

