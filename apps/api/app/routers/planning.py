from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime
from app.database import get_db
from app.auth import require_viewer, require_planner
from app.models.auth import User
from app.models.planning import Forecast, PlanningRecommendation
from app.models.inventory import StockOnHand, Item, Warehouse
from app.models.procurement import PurchaseOrder
from app.models.sales import SalesOrder
from app.models.logistics import Shipment

router = APIRouter(prefix="/api/planning", tags=["planning"])


class ForecastOut(BaseModel):
    id: int
    item_id: int
    warehouse_id: Optional[int]
    method: str
    horizon_days: int
    forecast_data: Optional[list]
    mae: Optional[float]
    rmse: Optional[float]
    mape: Optional[float]
    created_at: datetime

    class Config:
        from_attributes = True


class RecommendationOut(BaseModel):
    id: int
    recommendation_type: str
    item_id: int
    warehouse_id: Optional[int]
    vendor_id: Optional[int]
    quantity: Optional[float]
    urgency: str
    status: str
    details: Optional[dict]
    created_at: datetime

    class Config:
        from_attributes = True


@router.get("/forecasts", response_model=List[ForecastOut])
def list_forecasts(
    item_id: Optional[int] = None,
    db: Session = Depends(get_db),
    user: User = Depends(require_viewer),
):
    q = db.query(Forecast)
    if item_id:
        q = q.filter(Forecast.item_id == item_id)
    return q.order_by(Forecast.created_at.desc()).limit(100).all()


@router.post("/run-forecast")
def run_forecast(
    item_ids: Optional[List[int]] = None,
    horizon_days: int = 30,
    db: Session = Depends(get_db),
    user: User = Depends(require_planner),
):
    """Run demand forecasting for specified SKUs or all SKUs."""
    from packages.ml.forecasting import run_forecast_for_items

    results = run_forecast_for_items(db, item_ids, horizon_days)
    return {"message": f"Forecast completed for {len(results)} items", "results": results}


@router.post("/run-daily-plan")
def run_daily_plan(
    db: Session = Depends(get_db), user: User = Depends(require_planner)
):
    """Queue a daily planning job."""
    from app.worker.tasks import run_daily_planning

    run_daily_planning.delay()
    return {"message": "Daily planning job queued"}


@router.get("/recommendations", response_model=List[RecommendationOut])
def list_recommendations(
    status: Optional[str] = "open",
    db: Session = Depends(get_db),
    user: User = Depends(require_viewer),
):
    q = db.query(PlanningRecommendation)
    if status:
        q = q.filter(PlanningRecommendation.status == status)
    return q.order_by(PlanningRecommendation.created_at.desc()).all()


@router.put("/recommendations/{rec_id}/status")
def update_recommendation(
    rec_id: int,
    status: str,
    db: Session = Depends(get_db),
    user: User = Depends(require_planner),
):
    rec = (
        db.query(PlanningRecommendation)
        .filter(PlanningRecommendation.id == rec_id)
        .first()
    )
    if not rec:
        raise HTTPException(status_code=404, detail="Recommendation not found")
    rec.status = status
    db.commit()
    return {"id": rec.id, "status": rec.status}


@router.get("/dashboard/kpis")
def get_kpis(
    db: Session = Depends(get_db), user: User = Depends(require_viewer)
):
    """Return dashboard KPI metrics."""
    total_items = db.query(Item).filter(Item.is_active == True).count()
    total_warehouses = db.query(Warehouse).count()

    stocks = db.query(StockOnHand).all()
    items = {i.id: i for i in db.query(Item).all()}
    stockout_count = 0
    low_stock_count = 0
    total_stock_value = 0.0
    for s in stocks:
        item = items.get(s.item_id)
        if item:
            if s.quantity_on_hand <= 0:
                stockout_count += 1
            elif s.quantity_on_hand <= item.reorder_point:
                low_stock_count += 1
            total_stock_value += s.quantity_on_hand * item.unit_cost

    open_pos = db.query(PurchaseOrder).filter(
        PurchaseOrder.status.in_(["submitted", "approved"])
    ).count()
    draft_pos = db.query(PurchaseOrder).filter(PurchaseOrder.status == "draft").count()
    pending_sos = db.query(SalesOrder).filter(
        SalesOrder.status.in_(["pending", "confirmed"])
    ).count()
    in_transit = db.query(Shipment).filter(Shipment.status == "in_transit").count()
    exceptions = db.query(Shipment).filter(Shipment.status == "exception").count()

    delivered = db.query(Shipment).filter(Shipment.status == "delivered").all()
    on_time = sum(1 for s in delivered if s.is_on_time)
    otif = (on_time / len(delivered) * 100) if delivered else 0

    open_recs = db.query(PlanningRecommendation).filter(
        PlanningRecommendation.status == "open"
    ).count()
    critical_recs = db.query(PlanningRecommendation).filter(
        PlanningRecommendation.status == "open",
        PlanningRecommendation.urgency == "critical",
    ).count()

    return {
        "total_items": total_items,
        "total_warehouses": total_warehouses,
        "stockout_count": stockout_count,
        "low_stock_count": low_stock_count,
        "total_stock_value": round(total_stock_value, 2),
        "open_pos": open_pos,
        "draft_pos": draft_pos,
        "pending_sos": pending_sos,
        "in_transit_shipments": in_transit,
        "shipment_exceptions": exceptions,
        "otif_rate": round(otif, 1),
        "open_recommendations": open_recs,
        "critical_recommendations": critical_recs,
    }


@router.get("/dashboard/stockout-risk")
def get_stockout_risk(
    db: Session = Depends(get_db), user: User = Depends(require_viewer)
):
    """Return items at stockout risk."""
    stocks = db.query(StockOnHand).all()
    items = {i.id: i for i in db.query(Item).all()}
    risk_items = []
    for s in stocks:
        item = items.get(s.item_id)
        if item and item.reorder_point > 0:
            available = s.quantity_on_hand - s.quantity_reserved
            if available <= item.reorder_point * 1.2:
                daily_usage = item.reorder_qty / max(item.lead_time_days, 1)
                days_of_stock = (
                    int(available / daily_usage) if daily_usage > 0 else 999
                )
                risk_items.append(
                    {
                        "item_id": item.id,
                        "sku": item.sku,
                        "name": item.name,
                        "warehouse_id": s.warehouse_id,
                        "quantity_on_hand": s.quantity_on_hand,
                        "quantity_available": available,
                        "reorder_point": item.reorder_point,
                        "safety_stock": item.safety_stock,
                        "days_of_stock": days_of_stock,
                        "risk_level": (
                            "critical"
                            if available <= 0
                            else ("high" if available <= item.safety_stock else "medium")
                        ),
                    }
                )
    risk_items.sort(key=lambda x: x["days_of_stock"])
    return risk_items
