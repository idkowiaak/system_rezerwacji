from sqlalchemy import Column, Integer, String, Boolean, DateTime,Enum,func
from app.db.session import Base
import enum
class UserRole(str, enum.Enum):
    organizer = "organizer"
    fan = "fan"

class AuthProvider(str, enum.Enum):
    local= "local"
    google= "google"

class User(Base):
    __tablename__="users"
    id= Column(Integer, primary_key=True, index=True)
    email= Column(String, unique=True,nullable=False, index=True)
    display_name= Column(String, nullable=False)
    hashed_password = Column(String, nullable=True) # puste z google
    auth_provider=Column(Enum(AuthProvider), default=AuthProvider.local, nullable=False)
    google_sub= Column(String,unique=True,nullable=True)
    role=Column(Enum(UserRole), nullable=False)
    is_active=Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), default=func.now(), nullable=False)
