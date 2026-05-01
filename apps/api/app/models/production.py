from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime, Text, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class BOM(Base):
    __tablename__ = "boms"
    id = Column(Integer, primary_key=True, index=True)
    finished_item_id = Column(Integer, ForeignKey("items.id"), nullable=False)
    version = Column(String, default="1.0")
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    finished_item = relationship("Item", foreign_keys=[finished_item_id])
    lines = relationship("BOMLine", back_populates="bom")


class BOMLine(Base):
    __tablename__ = "bom_lines"
    id = Column(Integer, primary_key=True, index=True)
    bom_id = Column(Integer, ForeignKey("boms.id"), nullable=False)
    component_item_id = Column(Integer, ForeignKey("items.id"), nullable=False)
    quantity_per = Column(Float, nullable=False)
    unit_of_measure = Column(String, default="EA")
    bom = relationship("BOM", back_populates="lines")
    component_item = relationship("Item", foreign_keys=[component_item_id])


class WorkOrder(Base):
    __tablename__ = "work_orders"
    id = Column(Integer, primary_key=True, index=True)
    wo_number = Column(String, unique=True, nullable=False)
    bom_id = Column(Integer, ForeignKey("boms.id"), nullable=False)
    warehouse_id = Column(Integer, ForeignKey("warehouses.id"), nullable=False)
    quantity_to_produce = Column(Float, nullable=False)
    quantity_produced = Column(Float, default=0.0)
    status = Column(String, default="planned")  # planned, in_progress, completed, cancelled
    planned_start = Column(DateTime(timezone=True))
    planned_end = Column(DateTime(timezone=True))
    actual_start = Column(DateTime(timezone=True))
    actual_end = Column(DateTime(timezone=True))
    notes = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    bom = relationship("BOM")
    warehouse = relationship("Warehouse")
