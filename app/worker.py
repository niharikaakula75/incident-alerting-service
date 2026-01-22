from sqlalchemy.orm import Session
from sqlalchemy import select
from .db import SessionLocal
from . import models
from .services import rule_matches, deliver_with_retry
from .config import settings
import time


def run_worker_loop(stop_after_seconds: float | None = None):
    start = time.time()
    while True:
        if stop_after_seconds is not None and (time.time() - start) > stop_after_seconds:
            return

        db: Session = SessionLocal()
        try:
            # Find OPEN incidents that have 0 successful delivery attempts yet
            incidents = db.execute(
                select(models.Incident).where(models.Incident.status != models.IncidentStatus.RESOLVED)
                .order_by(models.Incident.created_at.desc())
                .limit(25)
            ).scalars().all()

            rules = db.execute(select(models.AlertRule).where(models.AlertRule.enabled == True)).scalars().all()

            for inc in incidents:
                # skip if already delivered successfully
                has_success = any(a.success for a in inc.delivery_attempts)
                if has_success:
                    continue

                # deliver if any rule matches
                if any(rule_matches(r, inc) for r in rules):
                    deliver_with_retry(db, inc)

        finally:
            db.close()

        time.sleep(settings.worker_poll_interval_seconds)
