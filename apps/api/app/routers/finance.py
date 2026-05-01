from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime
from app.database import get_db
from app.auth import require_viewer, require_planner
from app.models.finance import Invoice
from app.models.auth import User

router = APIRouter(prefix="/api/finance", tags=["finance"])


class InvoiceCreate(BaseModel):
    invoice_number: str
    reference_type: Optional[str] = None
    reference_id: Optional[int] = None
    vendor_id: Optional[int] = None
    customer_id: Optional[int] = None
    amount: float
    due_date: Optional[datetime] = None
    landed_cost_freight: float = 0.0
    landed_cost_duties: float = 0.0
    landed_cost_insurance: float = 0.0
    notes: Optional[str] = None


class InvoiceOut(BaseModel):
    id: int
    invoice_number: str
    reference_type: Optional[str]
    reference_id: Optional[int]
    vendor_id: Optional[int]
    customer_id: Optional[int]
    amount: float
    status: str
    due_date: Optional[datetime]
    paid_at: Optional[datetime]
    landed_cost_freight: float
    landed_cost_duties: float
    landed_cost_insurance: float
    notes: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


@router.get("/invoices", response_model=List[InvoiceOut])
def list_invoices(
    status: Optional[str] = None,
    db: Session = Depends(get_db),
    user: User = Depends(require_viewer),
):
    q = db.query(Invoice)
    if status:
        q = q.filter(Invoice.status == status)
    return q.order_by(Invoice.created_at.desc()).all()


@router.post("/invoices", response_model=InvoiceOut)
def create_invoice(
    data: InvoiceCreate,
    db: Session = Depends(get_db),
    user: User = Depends(require_planner),
):
    inv = Invoice(**data.dict())
    db.add(inv)
    db.commit()
    db.refresh(inv)
    return inv


@router.put("/invoices/{inv_id}/status")
def update_invoice_status(
    inv_id: int,
    status: str,
    db: Session = Depends(get_db),
    user: User = Depends(require_planner),
):
    inv = db.query(Invoice).filter(Invoice.id == inv_id).first()
    if not inv:
        raise HTTPException(status_code=404, detail="Invoice not found")
    inv.status = status
    if status == "paid":
        inv.paid_at = datetime.utcnow()
    db.commit()
    return {"id": inv.id, "status": inv.status}
