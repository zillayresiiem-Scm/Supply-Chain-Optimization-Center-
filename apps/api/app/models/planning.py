from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime, Text, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class Forecast(Base):
    __tablename__ = "forecasts"
    id = Column(Integer, primary_key=True, index=True)
    item_id = Column(Integer, ForeignKey("items.id"), nullable=False)
    warehouse_id = Column(Integer, ForeignKey("warehouses.id"))
    method = Column(String, nullable=False)
    horizon_days = Column(Integer, nullable=False)
    forecast_data = Column(JSON)  # list of {date, quantity}
    mae = Column(Float)
    rmse = Column(Float)
    mape = Column(Float)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    item = relationship("Item")
    warehouse = relationship("Warehouse")


class PlanningRecommendation(Base):
    __tablename__ = "planning_recommendations"
    id = Column(Integer, primary_key=True, index=True)
    recommendation_type = Column(String, nullable=False)  # po_draft, transfer, safety_stock_update
    item_id = Column(Integer, ForeignKey("items.id"), nullable=False)
    warehouse_id = Column(Integer, ForeignKey("warehouses.id"))
    vendor_id = Column(Integer, ForeignKey("vendors.id"))
    quantity = Column(Float)
    urgency = Column(String, default="normal")  # critical, high, normal, low
    status = Column(String, default="open")  # open, accepted, dismissed
    details = Column(JSON)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    item = relationship("Item")
    warehouse = relationship("Warehouse")
