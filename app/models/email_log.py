"""EmailLog model - Track all sent emails."""

from sqlalchemy import Column, Integer, String, DateTime, Text, Enum
from sqlalchemy.sql import func
from app.core.database import Base


class EmailLog(Base):
    __tablename__ = "email_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    recipient_email = Column(String(100), nullable=False, index=True)
    subject = Column(String(255), nullable=False)
    template = Column(String(50))
    status = Column(
        Enum("sent", "failed", "pending", name="email_status"),
        default="pending",
        index=True,
    )
    error_message = Column(Text)
    related_entity_type = Column(String(50))
    related_entity_id = Column(Integer)
    sent_at = Column(DateTime, server_default=func.now())
