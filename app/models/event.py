from sqlalchemy import Column, Integer, String, ForeignKey, Text, DateTime, JSON, Boolean, func
from sqlalchemy.orm import relationship
from app.db.session import Base

class Event(Base):
    __tablename__ = "events"
    id = Column(Integer, primary_key=True)
    organizer_id = Column(Integer,ForeignKey("users.id"),nullable=False)
    title = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    location = Column(String,nullable=False)
    start_time = Column(DateTime(timezone=True) ,nullable=False)
    performers = Column(JSON, nullable=False, default=list)
    is_active = Column(Boolean,default=True)
    is_visible = Column(Boolean,default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    organizer = relationship("User")
    ticket_types = relationship("TicketType", back_populates="event")