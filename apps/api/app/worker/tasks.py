from app.worker.celery_app import celery_app
from app.database import SessionLocal
from app.models.inventory import StockOnHand, Item
from app.models.procurement import PurchaseOrder, VendorItem
from app.models.planning import PlanningRecommendation
from app.models.logistics import Shipment
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


@celery_app.task(name="app.worker.tasks.run_daily_planning")
def run_daily_planning():
    """Generate daily replenishment recommendations."""
    db = SessionLocal()
    try:
        stocks = db.query(StockOnHand).all()
        items = {i.id: i for i in db.query(Item).filter(Item.is_active == True).all()}
        vendor_items = {}
        for vi in db.query(VendorItem).all():
            if vi.item_id not in vendor_items:
                vendor_items[vi.item_id] = vi

        created = 0
        for s in stocks:
            item = items.get(s.item_id)
            if not item:
                continue
            available = s.quantity_on_hand - s.quantity_reserved
            if available <= item.reorder_point:
                existing = (
                    db.query(PlanningRecommendation)
                    .filter(
                        PlanningRecommendation.item_id == item.id,
                        PlanningRecommendation.warehouse_id == s.warehouse_id,
                        PlanningRecommendation.recommendation_type == "po_draft",
                        PlanningRecommendation.status == "open",
                    )
                    .first()
                )
                if not existing:
                    vi = vendor_items.get(item.id)
                    urgency = (
                        "critical"
                        if available <= 0
                        else ("high" if available <= item.safety_stock else "normal")
                    )
                    rec = PlanningRecommendation(
                        recommendation_type="po_draft",
                        item_id=item.id,
                        warehouse_id=s.warehouse_id,
                        vendor_id=vi.vendor_id if vi else None,
                        quantity=item.reorder_qty or item.min_order_qty,
                        urgency=urgency,
                        details={
                            "current_stock": s.quantity_on_hand,
                            "reorder_point": item.reorder_point,
                            "suggested_qty": item.reorder_qty,
                            "unit_cost": vi.unit_cost if vi else item.unit_cost,
                        },
                    )
                    db.add(rec)
                    created += 1
        db.commit()
        logger.info(f"Daily planning: created {created} recommendations")
        return {"created": created}
    except Exception as e:
        logger.error(f"Daily planning error: {e}")
        db.rollback()
        raise
    finally:
        db.close()


@celery_app.task(name="app.worker.tasks.detect_stockout_risks")
def detect_stockout_risks():
    """Detect and flag stockout risk items."""
    db = SessionLocal()
    try:
        stocks = db.query(StockOnHand).all()
        items = {i.id: i for i in db.query(Item).all()}
        at_risk = []
        for s in stocks:
            item = items.get(s.item_id)
            if item and s.quantity_on_hand <= item.safety_stock:
                at_risk.append(
                    {"item_id": item.id, "sku": item.sku, "qty": s.quantity_on_hand}
                )
        logger.info(f"Stockout risk: {len(at_risk)} items at risk")
        return {"at_risk": at_risk}
    finally:
        db.close()


@celery_app.task(name="app.worker.tasks.flag_late_suppliers")
def flag_late_suppliers():
    """Flag POs that are past their expected delivery date."""
    db = SessionLocal()
    try:
        now = datetime.utcnow()
        late_pos = (
            db.query(PurchaseOrder)
            .filter(
                PurchaseOrder.status.in_(["submitted", "approved"]),
                PurchaseOrder.expected_delivery < now,
            )
            .all()
        )
        for po in late_pos:
            for line in po.lines:
                existing = (
                    db.query(PlanningRecommendation)
                    .filter(
                        PlanningRecommendation.recommendation_type == "supplier_late",
                        PlanningRecommendation.item_id == line.item_id,
                        PlanningRecommendation.status == "open",
                    )
                    .first()
                )
                if not existing:
                    rec = PlanningRecommendation(
                        recommendation_type="supplier_late",
                        item_id=line.item_id,
                        vendor_id=po.vendor_id,
                        urgency="high",
                        details={
                            "po_id": po.id,
                            "po_number": po.po_number,
                            "days_late": (now - po.expected_delivery).days,
                        },
                    )
                    db.add(rec)
        db.commit()
        return {"late_pos": len(late_pos)}
    finally:
        db.close()


@celery_app.task(name="app.worker.tasks.check_shipment_exceptions")
def check_shipment_exceptions():
    """Mark in-transit shipments that are past their promised date as exceptions."""
    db = SessionLocal()
    try:
        now = datetime.utcnow()
        overdue = (
            db.query(Shipment)
            .filter(
                Shipment.status == "in_transit",
                Shipment.promised_date < now,
            )
            .all()
        )
        for s in overdue:
            s.status = "exception"
        db.commit()
        return {"exceptions": len(overdue)}
    finally:
        db.close()


@celery_app.task(name="app.worker.tasks.generate_kpi_summary")
def generate_kpi_summary():
    """Generate and log a daily KPI summary."""
    db = SessionLocal()
    try:
        total_stock_value = 0.0
        stocks = db.query(StockOnHand).all()
        items = {i.id: i for i in db.query(Item).all()}
        for s in stocks:
            item = items.get(s.item_id)
            if item:
                total_stock_value += s.quantity_on_hand * item.unit_cost

        delivered = db.query(Shipment).filter(Shipment.status == "delivered").all()
        on_time = sum(1 for s in delivered if s.is_on_time)
        otif = (on_time / len(delivered) * 100) if delivered else 0

        summary = {
            "date": datetime.utcnow().isoformat(),
            "total_stock_value": round(total_stock_value, 2),
            "otif_rate": round(otif, 1),
            "open_recommendations": db.query(PlanningRecommendation)
            .filter(PlanningRecommendation.status == "open")
            .count(),
        }
        logger.info(f"KPI Summary: {summary}")
        return summary
    finally:
        db.close()
