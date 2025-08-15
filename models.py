# models.py
from sqlalchemy import Column, Integer, String, DateTime, Text
from database import Base
from datetime import datetime

class Ticket(Base):
    __tablename__ = "tickets"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    status = Column(String(50), nullable=False, default="Open")   # Open / In Progress / Closed
    priority = Column(String(20), nullable=False, default="Normal") # Low / Normal / High
    assignee = Column(String(100), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
