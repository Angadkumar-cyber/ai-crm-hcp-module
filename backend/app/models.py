from sqlalchemy import Column, Integer, String, Text, Date, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from .database import Base


class HCP(Base):
    """A doctor (Healthcare Professional) the rep can meet."""
    __tablename__ = "hcps"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    specialty = Column(String(100))
    hospital = Column(String(150))
    city = Column(String(100))
    email = Column(String(120))
    phone = Column(String(30))

    interactions = relationship("Interaction", back_populates="hcp")


class Interaction(Base):
    """One logged meeting/call with a doctor — mirrors the form fields exactly."""
    __tablename__ = "interactions"

    id = Column(Integer, primary_key=True, index=True)
    hcp_id = Column(Integer, ForeignKey("hcps.id"), nullable=True)
    hcp_name = Column(String(100))
    interaction_type = Column(String(30), default="Meeting")  # Meeting / Call / Visit
    interaction_date = Column(Date)
    topics_discussed = Column(Text)
    materials_shared = Column(Text)        # e.g. "Brochures, Leaflets"
    samples_distributed = Column(Text)     # e.g. "Product X samples"
    sentiment = Column(String(20))         # Positive / Neutral / Negative
    outcomes = Column(Text)
    follow_up_actions = Column(Text)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc),
                        onupdate=lambda: datetime.now(timezone.utc))

    hcp = relationship("HCP", back_populates="interactions")


class FollowUp(Base):
    """A reminder/task created by the schedule_followup tool."""
    __tablename__ = "follow_ups"

    id = Column(Integer, primary_key=True, index=True)
    interaction_id = Column(Integer, ForeignKey("interactions.id"), nullable=True)
    hcp_name = Column(String(100))
    action = Column(String(255))
    due_date = Column(Date)
    status = Column(String(20), default="Pending")
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))