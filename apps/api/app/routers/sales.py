from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime
from app.database import get_db
from app.auth import require_viewer, require_planner
from app.models.sales import Customer, SalesOrder, SalesOrderLine
from app.models.auth import User

router = APIRouter(prefix="/api/sales", tags=["sales"])


class CustomerCreate(BaseModel):
    code: str
    name: str
    contact_email: Optional[str] = None
    contact_phone: Optional[str] = None
    address: Optional[str] = None


class CustomerOut(BaseModel):
    id: int
    code: str
    name: str
    contact_email: Optional[str]
    is_active: bool

    class Config:
        from_attributes = True


@router.get("/customers", response_model=List[CustomerOut])
def list_customers(
    db: Session = Depends(get_db), user: User = Depends(require_viewer)
):
    return db.query(Customer).filter(Customer.is_active == True).all()


@router.post("/customers", response_model=CustomerOut)
def create_customer(
    data: CustomerCreate,
    db: Session = Depends(get_db),
    user: User = Depends(require_planner),
):
    c = Customer(**data.dict())
    db.add(c)
    db.commit()
    db.refresh(c)
    return c


class SOLineCreate(BaseModel):
    item_id: int
    quantity_ordered: float
    unit_price: float


class SOCreate(BaseModel):
    customer_id: int
    warehouse_id: int
    required_date: Optional[datetime] = None
    notes: Optional[str] = None
    lines: List[SOLineCreate]


class SOLineOut(BaseModel):
    id: int
    item_id: int
    quantity_ordered: float
    quantity_allocated: float
    quantity_shipped: float
    unit_price: float
    is_backorder: bool

    class Config:
        from_attributes = True


class SOOut(BaseModel):
    id: int
    so_number: str
    customer_id: int
    warehouse_id: int
    status: str
    total_amount: float
    required_date: Optional[datetime]
    created_at: datetime
    lines: List[SOLineOut]

    class Config:
        from_attributes = True


@router.get("/orders", response_model=List[SOOut])
def list_orders(
    status: Optional[str] = None,
    db: Session = Depends(get_db),
    user: User = Depends(require_viewer),
):
    q = db.query(SalesOrder)
    if status:
        q = q.filter(SalesOrder.status == status)
    return q.order_by(SalesOrder.created_at.desc()).all()


@router.post("/orders", response_model=SOOut)
def create_order(
    data: SOCreate,
    db: Session = Depends(get_db),
    user: User = Depends(require_planner),
):
    count = db.query(SalesOrder).count()
    so_number = f"SO-{count+1:05d}"
    total = sum(l.quantity_ordered * l.unit_price for l in data.lines)
    so = SalesOrder(
        so_number=so_number,
        customer_id=data.customer_id,
        warehouse_id=data.warehouse_id,
        required_date=data.required_date,
        notes=data.notes,
        total_amount=total,
    )
    db.add(so)
    db.flush()
    for line in data.lines:
        db.add(SalesOrderLine(sales_order_id=so.id, **line.dict()))
    db.commit()
    db.refresh(so)
    return so


@router.put("/orders/{so_id}/status")
def update_so_status(
    so_id: int,
    status: str,
    db: Session = Depends(get_db),
    user: User = Depends(require_planner),
):
    so = db.query(SalesOrder).filter(SalesOrder.id == so_id).first()
    if not so:
        raise HTTPException(status_code=404, detail="Order not found")
    so.status = status
    db.commit()
    return {"id": so.id, "status": so.status}
