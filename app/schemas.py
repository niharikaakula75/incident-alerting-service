from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from .models import Severity, IncidentStatus


class IncidentCreate(BaseModel):
    title: str = Field(min_length=2, max_length=200)
    description: Optional[str] = Field(default=None, max_length=5000)
    service: str = Field(min_length=2, max_length=120)
    severity: Severity


class IncidentUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=2, max_length=200)
    description: Optional[str] = Field(default=None, max_length=5000)
    service: Optional[str] = Field(default=None, min_length=2, max_length=120)
    severity: Optional[Severity] = None


class DeliveryAttemptOut(BaseModel):
    attempt_number: int
    success: bool
    error_message: Optional[str]
    created_at: datetime


class IncidentOut(BaseModel):
    id: int
    title: str
    description: Optional[str]
    service: str
    severity: Severity
    status: IncidentStatus
    created_at: datetime
    updated_at: datetime
    delivery_attempts: List[DeliveryAttemptOut] = []

    class Config:
        from_attributes = True


class AlertRuleCreate(BaseModel):
    name: str = Field(min_length=2, max_length=200)
    service: str = Field(min_length=2, max_length=120)
    min_severity: Severity = Severity.MEDIUM
    keyword: Optional[str] = Field(default=None, max_length=120)
    enabled: bool = True


class AlertRuleOut(BaseModel):
    id: int
    name: str
    service: str
    min_severity: Severity
    keyword: Optional[str]
    enabled: bool
    created_at: datetime

    class Config:
        from_attributes = True
