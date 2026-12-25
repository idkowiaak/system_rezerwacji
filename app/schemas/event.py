from typing import Optional
from pydantic import BaseModel, field_validator,ConfigDict
from datetime import timezone
from app.schemas.ticket_type import TicketTypeCreate
from app.schemas.ticket_type import TicketTypeRead
from datetime import datetime

class EventCreate(BaseModel):
    title:str
    description:Optional[str] = None
    location:str
    start_time:datetime
    performers: list[str]
    is_visible: bool = False
    ticket_types: Optional[list[TicketTypeCreate]] = []
    @field_validator("start_time")
    @classmethod
    def time_check(cls, value:datetime) -> datetime:
        if value.tzinfo is None:
            value = value.replace(tzinfo=timezone.utc)
        if value <= datetime.now(timezone.utc):
            raise ValueError("Data wydarzenia musi być w przyszłosci")
        return value
    @field_validator("performers")
    @classmethod
    def performers_check(cls, value: list[str]) -> list[str]:
        for p in value:
            if not p.strip():
                raise ValueError("Nazwa wykonawcy nie moze byc pusta")
        return value
class EventUpdate(BaseModel):
    title:Optional[str] = None
    description:Optional[str] = None
    location:Optional[str] = None
    start_time:Optional[datetime] = None
    performers: Optional[list[str]] = None
    is_visible: Optional[bool] = None
    ticket_types: Optional[list[TicketTypeCreate]] = []

class EventRead(BaseModel):
    id: int
    organizer_id:int
    title: str
    description:Optional[str] = None
    location:str
    start_time: datetime
    performers:list[str]
    is_active:bool
    is_visible:bool
    updated_at:Optional[datetime] = None
    created_at:datetime
    ticket_types:list[TicketTypeRead] = []
    model_config = ConfigDict(from_attributes=True)