from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from .db import get_db
from . import schemas, models, services

router = APIRouter(prefix="/api/v1")


@router.post("/incidents", response_model=schemas.IncidentOut)
def create_incident(payload: schemas.IncidentCreate, db: Session = Depends(get_db)):
    inc = services.create_incident(db, payload.title, payload.description, payload.service, payload.severity)
    return inc


@router.get("/incidents", response_model=list[schemas.IncidentOut])
def list_incidents(status: models.IncidentStatus | None = None, service: str | None = None, db: Session = Depends(get_db)):
    return services.list_incidents(db, status, service)


@router.get("/incidents/{incident_id}", response_model=schemas.IncidentOut)
def get_incident(incident_id: int, db: Session = Depends(get_db)):
    inc = services.get_incident(db, incident_id)
    if not inc:
        raise HTTPException(status_code=404, detail="Incident not found")
    return inc


@router.post("/incidents/{incident_id}/ack", response_model=schemas.IncidentOut)
def ack_incident(incident_id: int, db: Session = Depends(get_db)):
    inc = services.get_incident(db, incident_id)
    if not inc:
        raise HTTPException(status_code=404, detail="Incident not found")
    return services.ack_incident(db, inc)


@router.post("/incidents/{incident_id}/resolve", response_model=schemas.IncidentOut)
def resolve_incident(incident_id: int, db: Session = Depends(get_db)):
    inc = services.get_incident(db, incident_id)
    if not inc:
        raise HTTPException(status_code=404, detail="Incident not found")
    return services.resolve_incident(db, inc)


@router.post("/rules", response_model=schemas.AlertRuleOut)
def create_rule(payload: schemas.AlertRuleCreate, db: Session = Depends(get_db)):
    rule = services.create_rule(db, payload.name, payload.service, payload.min_severity, payload.keyword, payload.enabled)
    return rule


@router.get("/rules", response_model=list[schemas.AlertRuleOut])
def list_rules(db: Session = Depends(get_db)):
    return services.list_rules(db)
