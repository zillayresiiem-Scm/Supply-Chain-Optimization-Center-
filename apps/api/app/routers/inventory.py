from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime
from app.database import get_db
from app.auth import require_viewer, require_planner
from app.models.inventory import Warehouse, Item, InventoryTransaction, StockOnHand
from app.models.auth import User

router = APIRouter(prefix="/api/inventory", tags=["inventory"])


# --- Warehouses ---
class WarehouseCreate(BaseModel):
    code: str
    name: str
    location: Optional[str] = None


class WarehouseOut(BaseModel):
    id: int
    code: str
    name: str
    location: Optional[str]
    is_active: bool

    class Config:
        from_attributes = True


@router.get("/warehouses", response_model=List[WarehouseOut])
def list_warehouses(
    db: Session = Depends(get_db), user: User = Depends(require_viewer)
):
    return db.query(Warehouse).filter(Warehouse.is_active == True).all()


@router.post("/warehouses", response_model=WarehouseOut)
def create_warehouse(
    data: WarehouseCreate,
    db: Session = Depends(get_db),
    user: User = Depends(require_planner),
):
    wh = Warehouse(**data.dict())
    db.add(wh)
    db.commit()
    db.refresh(wh)
    return wh


# --- Items ---
class ItemCreate(BaseModel):
    sku: str
    name: str
    description: Optional[str] = None
    unit_of_measure: str = "EA"
    unit_cost: float = 0.0
    reorder_point: float = 0.0
    reorder_qty: float = 0.0
    safety_stock: float = 0.0
    lead_time_days: int = 7
    category: Optional[str] = None


class ItemOut(BaseModel):
    id: int
    sku: str
    name: str
    description: Optional[str]
    unit_of_measure: str
    unit_cost: float
    reorder_point: float
    reorder_qty: float
    safety_stock: float
    lead_time_days: int
    category: Optional[str]
    is_active: bool

    class Config:
        from_attributes = True


@router.get("/items", response_model=List[ItemOut])
def list_items(db: Session = Depends(get_db), user: User = Depends(require_viewer)):
    return db.query(Item).filter(Item.is_active == True).all()


@router.get("/items/{item_id}", response_model=ItemOut)
def get_item(
    item_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(require_viewer),
):
    item = db.query(Item).filter(Item.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    return item


@router.post("/items", response_model=ItemOut)
def create_item(
    data: ItemCreate,
    db: Session = Depends(get_db),
    user: User = Depends(require_planner),
):
    item = Item(**data.dict())
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@router.put("/items/{item_id}", response_model=ItemOut)
def update_item(
    item_id: int,
    data: ItemCreate,
    db: Session = Depends(get_db),
    user: User = Depends(require_planner),
):
    item = db.query(Item).filter(Item.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    for k, v in data.dict().items():
        setattr(item, k, v)
    db.commit()
    db.refresh(item)
    return item


# --- Stock on Hand ---
class StockOnHandOut(BaseModel):
    id: int
    item_id: int
    warehouse_id: int
    quantity_on_hand: float
    quantity_reserved: float
    quantity_in_transit: float

    class Config:
        from_attributes = True


@router.get("/stock", response_model=List[StockOnHandOut])
def list_stock(
    warehouse_id: Optional[int] = None,
    item_id: Optional[int] = None,
    db: Session = Depends(get_db),
    user: User = Depends(require_viewer),
):
    q = db.query(StockOnHand)
    if warehouse_id:
        q = q.filter(StockOnHand.warehouse_id == warehouse_id)
    if item_id:
        q = q.filter(StockOnHand.item_id == item_id)
    return q.all()


# --- Transactions ---
class TransactionCreate(BaseModel):
    item_id: int
    warehouse_id: int
    transaction_type: str
    quantity: float
    notes: Optional[str] = None


class TransactionOut(BaseModel):
    id: int
    item_id: int
    warehouse_id: int
    transaction_type: str
    quantity: float
    notes: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


@router.post("/transactions", response_model=TransactionOut)
def create_transaction(
    data: TransactionCreate,
    db: Session = Depends(get_db),
    user: User = Depends(require_planner),
):
    txn = InventoryTransaction(**data.dict())
    db.add(txn)
    soh = db.query(StockOnHand).filter(
        StockOnHand.item_id == data.item_id,
        StockOnHand.warehouse_id == data.warehouse_id,
    ).first()
    if not soh:
        soh = StockOnHand(
            item_id=data.item_id, warehouse_id=data.warehouse_id, quantity_on_hand=0.0
        )
        db.add(soh)
    sign_map = {
        "receipt": 1,
        "transfer_in": 1,
        "production_output": 1,
        "issue": -1,
        "transfer_out": -1,
        "production_input": -1,
        "adjustment": 1,
    }
    soh.quantity_on_hand += data.quantity * sign_map.get(data.transaction_type, 1)
    db.commit()
    db.refresh(txn)
    return txn


@router.get("/transactions", response_model=List[TransactionOut])
def list_transactions(
    item_id: Optional[int] = None,
    warehouse_id: Optional[int] = None,
    db: Session = Depends(get_db),
    user: User = Depends(require_viewer),
):
    q = db.query(InventoryTransaction)
    if item_id:
        q = q.filter(InventoryTransaction.item_id == item_id)
    if warehouse_id:
        q = q.filter(InventoryTransaction.warehouse_id == warehouse_id)
    return q.order_by(InventoryTransaction.created_at.desc()).limit(100).all()
