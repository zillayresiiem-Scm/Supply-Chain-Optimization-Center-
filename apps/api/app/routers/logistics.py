from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime
from app.database import get_db
from app.auth import require_viewer, require_planner
from app.models.logistics import Shipment, ShipmentEvent
from app.models.auth import User

router = APIRouter(prefix="/api/logistics", tags=["logistics"])


class ShipmentCreate(BaseModel):
    direction: str
    reference_type: Optional[str] = None
    reference_id: Optional[int] = None
    carrier: Optional[str] = None
    tracking_number: Optional[str] = None
    origin: Optional[str] = None
    destination: Optional[str] = None
    promised_date: Optional[datetime] = None


class ShipmentOut(BaseModel):
    id: int
    shipment_number: str
    direction: str
    carrier: Optional[str]
    tracking_number: Optional[str]
    origin: Optional[str]
    destination: Optional[str]
    status: str
    promised_date: Optional[datetime]
    actual_delivery: Optional[datetime]
    is_on_time: Optional[bool]
    created_at: datetime

    class Config:
        from_attributes = True


@router.get("/shipments", response_model=List[ShipmentOut])
def list_shipments(
    status: Optional[str] = None,
    db: Session = Depends(get_db),
    user: User = Depends(require_viewer),
):
    q = db.query(Shipment)
    if status:
        q = q.filter(Shipment.status == status)
    return q.order_by(Shipment.created_at.desc()).all()


@router.post("/shipments", response_model=ShipmentOut)
def create_shipment(
    data: ShipmentCreate,
    db: Session = Depends(get_db),
    user: User = Depends(require_planner),
):
    count = db.query(Shipment).count()
    s = Shipment(shipment_number=f"SHIP-{count+1:05d}", **data.dict())
    db.add(s)
    db.commit()
    db.refresh(s)
    return s


class ShipmentEventCreate(BaseModel):
    event_type: str
    location: Optional[str] = None
    description: Optional[str] = None


class ShipmentEventOut(BaseModel):
    id: int
    shipment_id: int
    event_type: str
    location: Optional[str]
    description: Optional[str]
    occurred_at: datetime

    class Config:
        from_attributes = True


@router.post("/shipments/{shipment_id}/events", response_model=ShipmentEventOut)
def add_event(
    shipment_id: int,
    data: ShipmentEventCreate,
    db: Session = Depends(get_db),
    user: User = Depends(require_planner),
):
    s = db.query(Shipment).filter(Shipment.id == shipment_id).first()
    if not s:
        raise HTTPException(status_code=404, detail="Shipment not found")
    event = ShipmentEvent(shipment_id=shipment_id, **data.dict())
    db.add(event)
    if data.event_type == "delivered":
        s.status = "delivered"
        s.actual_delivery = datetime.utcnow()
        s.is_on_time = s.promised_date is None or s.actual_delivery <= s.promised_date
    db.commit()
    db.refresh(event)
    return event
