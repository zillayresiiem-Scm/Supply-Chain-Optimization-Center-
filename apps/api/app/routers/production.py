from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime
from app.database import get_db
from app.auth import require_viewer, require_planner
from app.models.production import BOM, BOMLine, WorkOrder
from app.models.auth import User

router = APIRouter(prefix="/api/production", tags=["production"])


class BOMLineCreate(BaseModel):
    component_item_id: int
    quantity_per: float
    unit_of_measure: str = "EA"


class BOMCreate(BaseModel):
    finished_item_id: int
    version: str = "1.0"
    lines: List[BOMLineCreate]


class BOMLineOut(BaseModel):
    id: int
    component_item_id: int
    quantity_per: float
    unit_of_measure: str

    class Config:
        from_attributes = True


class BOMOut(BaseModel):
    id: int
    finished_item_id: int
    version: str
    is_active: bool
    lines: List[BOMLineOut]

    class Config:
        from_attributes = True


@router.get("/boms", response_model=List[BOMOut])
def list_boms(db: Session = Depends(get_db), user: User = Depends(require_viewer)):
    return db.query(BOM).all()


@router.post("/boms", response_model=BOMOut)
def create_bom(
    data: BOMCreate,
    db: Session = Depends(get_db),
    user: User = Depends(require_planner),
):
    bom = BOM(finished_item_id=data.finished_item_id, version=data.version)
    db.add(bom)
    db.flush()
    for line in data.lines:
        db.add(BOMLine(bom_id=bom.id, **line.dict()))
    db.commit()
    db.refresh(bom)
    return bom


class WorkOrderCreate(BaseModel):
    bom_id: int
    warehouse_id: int
    quantity_to_produce: float
    planned_start: Optional[datetime] = None
    planned_end: Optional[datetime] = None


class WorkOrderOut(BaseModel):
    id: int
    wo_number: str
    bom_id: int
    warehouse_id: int
    quantity_to_produce: float
    quantity_produced: float
    status: str
    planned_start: Optional[datetime]
    planned_end: Optional[datetime]
    created_at: datetime

    class Config:
        from_attributes = True


@router.get("/work-orders", response_model=List[WorkOrderOut])
def list_work_orders(
    db: Session = Depends(get_db), user: User = Depends(require_viewer)
):
    return db.query(WorkOrder).order_by(WorkOrder.created_at.desc()).all()


@router.post("/work-orders", response_model=WorkOrderOut)
def create_work_order(
    data: WorkOrderCreate,
    db: Session = Depends(get_db),
    user: User = Depends(require_planner),
):
    count = db.query(WorkOrder).count()
    wo = WorkOrder(wo_number=f"WO-{count+1:05d}", **data.dict())
    db.add(wo)
    db.commit()
    db.refresh(wo)
    return wo
