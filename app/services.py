from sqlalchemy.orm import Session
from sqlalchemy import select
from datetime import datetime
from . import models
from .config import settings
import time


SEVERITY_ORDER = {
    models.Severity.LOW: 1,
    models.Severity.MEDIUM: 2,
    models.Severity.HIGH: 3,
    models.Severity.CRITICAL: 4,
}


def severity_gte(a: models.Severity, b: models.Severity) -> bool:
    return SEVERITY_ORDER[a] >= SEVERITY_ORDER[b]


def create_incident(db: Session, title: str, description: str | None, service: str, severity: models.Severity) -> models.Incident:
    incident = models.Incident(title=title, description=description, service=service, severity=severity)
    db.add(incident)
    db.commit()
    db.refresh(incident)
    return incident


def list_incidents(db: Session, status: models.IncidentStatus | None, service: str | None) -> list[models.Incident]:
    stmt = select(models.Incident).order_by(models.Incident.created_at.desc())
    if status:
        stmt = stmt.where(models.Incident.status == status)
    if service:
        stmt = stmt.where(models.Incident.service == service)
    return list(db.execute(stmt).scalars().all())


def get_incident(db: Session, incident_id: int) -> models.Incident | None:
    return db.get(models.Incident, incident_id)


def ack_incident(db: Session, incident: models.Incident) -> models.Incident:
    if incident.status != models.IncidentStatus.RESOLVED:
        incident.status = models.IncidentStatus.ACKED
        incident.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(incident)
    return incident


def resolve_incident(db: Session, incident: models.Incident) -> models.Incident:
    incident.status = models.IncidentStatus.RESOLVED
    incident.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(incident)
    return incident


def create_rule(db: Session, name: str, service: str, min_severity: models.Severity, keyword: str | None, enabled: bool) -> models.AlertRule:
    rule = models.AlertRule(name=name, service=service, min_severity=min_severity, keyword=keyword, enabled=enabled)
    db.add(rule)
    db.commit()
    db.refresh(rule)
    return rule


def list_rules(db: Session) -> list[models.AlertRule]:
    stmt = select(models.AlertRule).order_by(models.AlertRule.created_at.desc())
    return list(db.execute(stmt).scalars().all())


def rule_matches(rule: models.AlertRule, incident: models.Incident) -> bool:
    if not rule.enabled:
        return False
    if rule.service.lower() != incident.service.lower():
        return False
    if not severity_gte(incident.severity, rule.min_severity):
        return False
    if rule.keyword:
        hay = (incident.title + " " + (incident.description or "")).lower()
        if rule.keyword.lower() not in hay:
            return False
    return True


def simulate_delivery(incident: models.Incident) -> None:
    # Simulate external call (Slack/email/pager). Here just print.
    print(f"[ALERT] service={incident.service} severity={incident.severity} id={incident.id} title='{incident.title}'")


def deliver_with_retry(db: Session, incident: models.Incident) -> None:
    # A simple retry loop with backoff for demo purposes
    for attempt in range(1, settings.max_delivery_attempts + 1):
        da = models.DeliveryAttempt(incident_id=incident.id, attempt_number=attempt, success=False)
        try:
            simulate_delivery(incident)
            da.success = True
            da.error_message = None
            db.add(da)
            db.commit()
            return
        except Exception as ex:
            da.success = False
            da.error_message = str(ex)[:500]
            db.add(da)
            db.commit()
            # backoff
            time.sleep(min(2 ** (attempt - 1), 8))
