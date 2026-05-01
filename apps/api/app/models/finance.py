from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime, Text, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class Invoice(Base):
    __tablename__ = "invoices"
    id = Column(Integer, primary_key=True, index=True)
    invoice_number = Column(String, unique=True, nullable=False)
    reference_type = Column(String)  # purchase_order, sales_order
    reference_id = Column(Integer)
    vendor_id = Column(Integer, ForeignKey("vendors.id"))
    customer_id = Column(Integer, ForeignKey("customers.id"))
    amount = Column(Float, nullable=False)
    status = Column(String, default="pending")  # pending, approved, paid, overdue
    due_date = Column(DateTime(timezone=True))
    paid_at = Column(DateTime(timezone=True))
    landed_cost_freight = Column(Float, default=0.0)
    landed_cost_duties = Column(Float, default=0.0)
    landed_cost_insurance = Column(Float, default=0.0)
    notes = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    vendor = relationship("Vendor")
    customer = relationship("Customer")
