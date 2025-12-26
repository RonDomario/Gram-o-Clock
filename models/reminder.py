from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, JSON, CheckConstraint
from sqlalchemy.orm import relationship
from .base import Base
import datetime


class Reminder(Base):
    __tablename__ = "reminders"
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey('users.id', ondelete='CASCADE'), nullable=False, index=True)
    message = Column(Text, nullable=False)
    timezone = Column(String(50), default='UTC')
    schedule_type = Column(String(20), nullable=False)  # Once, daily, weekly, monthly, custom
    scheduled_at = Column(DateTime, nullable=False, index=True)  # For one-time reminders
    next_trigger_at = Column(DateTime, nullable=False,
                             index=True)  # For recurring reminders - next execution time
    recurrence_rule = Column(JSON, nullable=True)  # Recurrence rules as JSON
    status = Column(String(20), default='active', nullable=False)  # Active, paused, completed, cancelled
    created_at = Column(DateTime, default=datetime.datetime.now(datetime.UTC))
    updated_at = Column(DateTime, default=datetime.datetime.now(datetime.UTC),
                        onupdate=datetime.datetime.now(datetime.UTC))
    user = relationship("User", back_populates="reminders")

    __table_args__ = (
        CheckConstraint(
            "schedule_type IN ('once', 'daily', 'weekly', 'monthly', 'custom')",
            name='check_schedule_type'
        ),
        CheckConstraint(
            "status IN ('active', 'paused', 'completed', 'cancelled')",
            name='check_status'
        ),
    )
