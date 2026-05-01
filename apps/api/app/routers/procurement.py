from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime
from app.database import get_db
from app.auth import require_viewer, require_planner
from app.models.procurement import Vendor, VendorItem, PurchaseOrder, PurchaseOrderLine
from app.models.auth import User

router = APIRouter(prefix="/api/procurement", tags=["procurement"])


class VendorCreate(BaseModel):
    code: str
    name: str
    contact_email: Optional[str] = None
    contact_phone: Optional[str] = None
    address: Optional[str] = None
    rating: float = 3.0


class VendorOut(BaseModel):
    id: int
    code: str
    name: str
    contact_email: Optional[str]
    rating: float
    is_active: bool

    class Config:
        from_attributes = True


@router.get("/vendors", response_model=List[VendorOut])
def list_vendors(
    db: Session = Depends(get_db), user: User = Depends(require_viewer)
):
    return db.query(Vendor).filter(Vendor.is_active == True).all()


@router.post("/vendors", response_model=VendorOut)
def create_vendor(
    data: VendorCreate,
    db: Session = Depends(get_db),
    user: User = Depends(require_planner),
):
    vendor = Vendor(**data.dict())
    db.add(vendor)
    db.commit()
    db.refresh(vendor)
    return vendor


class POLineCreate(BaseModel):
    item_id: int
    quantity_ordered: float
    unit_cost: float


class POCreate(BaseModel):
    vendor_id: int
    warehouse_id: int
    expected_delivery: Optional[datetime] = None
    notes: Optional[str] = None
    lines: List[POLineCreate]


class POLineOut(BaseModel):
    id: int
    item_id: int
    quantity_ordered: float
    quantity_received: float
    unit_cost: float

    class Config:
        from_attributes = True


class POOut(BaseModel):
    id: int
    po_number: str
    vendor_id: int
    warehouse_id: int
    status: str
    total_amount: float
    expected_delivery: Optional[datetime]
    notes: Optional[str]
    created_at: datetime
    lines: List[POLineOut]

    class Config:
        from_attributes = True


@router.get("/purchase-orders", response_model=List[POOut])
def list_pos(
    status: Optional[str] = None,
    db: Session = Depends(get_db),
    user: User = Depends(require_viewer),
):
    q = db.query(PurchaseOrder)
    if status:
        q = q.filter(PurchaseOrder.status == status)
    return q.order_by(PurchaseOrder.created_at.desc()).all()


@router.post("/purchase-orders", response_model=POOut)
def create_po(
    data: POCreate,
    db: Session = Depends(get_db),
    user: User = Depends(require_planner),
):
    count = db.query(PurchaseOrder).count()
    po_number = f"PO-{count+1:05d}"
    total = sum(l.quantity_ordered * l.unit_cost for l in data.lines)
    po = PurchaseOrder(
        po_number=po_number,
        vendor_id=data.vendor_id,
        warehouse_id=data.warehouse_id,
        expected_delivery=data.expected_delivery,
        notes=data.notes,
        total_amount=total,
    )
    db.add(po)
    db.flush()
    for line in data.lines:
        db.add(PurchaseOrderLine(purchase_order_id=po.id, **line.dict()))
    db.commit()
    db.refresh(po)
    return po


@router.put("/purchase-orders/{po_id}/status")
def update_po_status(
    po_id: int,
    status: str,
    db: Session = Depends(get_db),
    user: User = Depends(require_planner),
):
    po = db.query(PurchaseOrder).filter(PurchaseOrder.id == po_id).first()
    if not po:
        raise HTTPException(status_code=404, detail="PO not found")
    po.status = status
    db.commit()
    return {"id": po.id, "status": po.status}


@router.get("/purchase-orders/{po_id}", response_model=POOut)
def get_po(
    po_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(require_viewer),
):
    po = db.query(PurchaseOrder).filter(PurchaseOrder.id == po_id).first()
    if not po:
        raise HTTPException(status_code=404, detail="PO not found")
    return po
