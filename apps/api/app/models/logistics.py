from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime, Text, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class Shipment(Base):
    __tablename__ = "shipments"
    id = Column(Integer, primary_key=True, index=True)
    shipment_number = Column(String, unique=True, nullable=False)
    direction = Column(String, nullable=False)  # inbound, outbound
    reference_type = Column(String)  # purchase_order, sales_order
    reference_id = Column(Integer)
    carrier = Column(String)
    tracking_number = Column(String)
    origin = Column(String)
    destination = Column(String)
    status = Column(String, default="pending")  # pending, in_transit, delivered, exception
    promised_date = Column(DateTime(timezone=True))
    actual_delivery = Column(DateTime(timezone=True))
    is_on_time = Column(Boolean)
    notes = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    events = relationship("ShipmentEvent", back_populates="shipment")


class ShipmentEvent(Base):
    __tablename__ = "shipment_events"
    id = Column(Integer, primary_key=True, index=True)
    shipment_id = Column(Integer, ForeignKey("shipments.id"), nullable=False)
    event_type = Column(String, nullable=False)
    location = Column(String)
    description = Column(Text)
    occurred_at = Column(DateTime(timezone=True), server_default=func.now())
    shipment = relationship("Shipment", back_populates="events")
