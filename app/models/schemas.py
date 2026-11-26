from datetime import datetime
from enum import Enum
from typing import Any
from pydantic import BaseModel, Field


class TaskStatus(str, Enum):
    RECEIVED = "RECEIVED"
    PENDING_APPROVAL = "PENDING_APPROVAL"
    AUTO_EXECUTED = "AUTO_EXECUTED"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"


class TaskIngestRequest(BaseModel):
    skill_type: str = Field(..., min_length=1, examples=["invoice_extract"])
    raw_input: str = Field(..., min_length=1)


class TaskResponse(BaseModel):
    id: str
    skill_type: str
    status: TaskStatus
    raw_input: str
    llm_output: dict[str, Any] | None = None
    proposed_action: dict[str, Any] | None = None
    confidence: float | None = None
    created_at: datetime
    updated_at: datetime


class InvoiceExtraction(BaseModel):
    supplier_name: str | None = None
    invoice_number: str | None = None
    invoice_date: str | None = None
    amount_ht: float | None = None
    amount_tva: float | None = None
    amount_ttc: float | None = None
    currency: str = "EUR"
    confidence: float = Field(default=0.0, ge=0.0, le=1.0)