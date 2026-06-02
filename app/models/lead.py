from sqlalchemy import Column, String, Integer, DateTime, JSON, ForeignKey, Boolean
from sqlalchemy.sql import func
from .base import Base
import uuid

class Lead(Base):
    __tablename__ = "leads"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String, nullable=True) # Minimization: only collect if needed
    phone = Column(String, unique=True, index=True) # Hashed/Encrypted in prod
    email = Column(String, unique=True, index=True, nullable=True)
    
    intent_type = Column(String) # 'BUY', 'SELL', 'RENT'
    budget = Column(String, nullable=True)
    location_pref = Column(String, nullable=True)
    timeline = Column(String, nullable=True)
    
    intent_score = Column(Integer, default=0)
    is_qualified = Column(Boolean, default=False)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Privacy Retention: date after which PII should be anonymized
    retention_expiry = Column(DateTime(timezone=True), nullable=True)
    is_anonymized = Column(Boolean, default=False)

class ChatSession(Base):
    __tablename__ = "chat_sessions"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    channel = Column(String) # 'WHATSAPP', 'SMS', 'WEB'
    user_identifier = Column(String, index=True) # Phone number or Web ID
    
    current_state = Column(JSON) # LangGraph State snapshot
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    last_interaction = Column(DateTime(timezone=True), onupdate=func.now())
