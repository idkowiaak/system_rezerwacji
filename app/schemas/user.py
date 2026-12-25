from pydantic import BaseModel,EmailStr, Field, ConfigDict
from app.models import UserRole
from datetime import datetime

class UserCreate(BaseModel):
    email: EmailStr
    display_name:str = Field(min_length=2)
    password: str = Field(min_length=8)
    role:UserRole

class UserRead(BaseModel):
    id: int
    email:EmailStr
    display_name:str
    role:UserRole
    auth_provider: str
    is_active:bool
    created_at:datetime
    model_config = ConfigDict(from_attributes=True)
