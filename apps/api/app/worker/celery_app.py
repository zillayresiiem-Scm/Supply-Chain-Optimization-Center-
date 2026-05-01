from celery import Celery
from celery.schedules import crontab
from app.config import settings

celery_app = Celery(
    "scm_worker",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
    include=["app.worker.tasks"],
)

celery_app.conf.beat_schedule = {
    "daily-planning": {
        "task": "app.worker.tasks.run_daily_planning",
        "schedule": crontab(hour=6, minute=0),
    },
    "stockout-detection": {
        "task": "app.worker.tasks.detect_stockout_risks",
        "schedule": crontab(hour="*/4"),
    },
    "supplier-late-flags": {
        "task": "app.worker.tasks.flag_late_suppliers",
        "schedule": crontab(hour=7, minute=0),
    },
    "shipment-exceptions": {
        "task": "app.worker.tasks.check_shipment_exceptions",
        "schedule": crontab(hour=8, minute=0),
    },
    "kpi-summary": {
        "task": "app.worker.tasks.generate_kpi_summary",
        "schedule": crontab(hour=9, minute=0),
    },
}
celery_app.conf.timezone = "UTC"
