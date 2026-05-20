from enum import Enum
from typing import Any, Dict, Optional

from pydantic import BaseModel, Field, constr


class OutcomeStatus(str, Enum):
    complete = 'complete'
    more_info_needed = 'more_info_needed'
    no_documentation_required = 'no_documentation_required'


class VendorEngine(str, Enum):
    mcg = 'MCG'
    carelon = 'Carelon'
    evicore = 'Evicore'


class DTRRequest(BaseModel):
    correlation_id: constr(strip_whitespace=True, min_length=1)
    procedure_category: constr(strip_whitespace=True, min_length=1)
    procedure_code: Optional[str] = None
    member_id: Optional[str] = None
    patient_id: Optional[str] = None
    requester_id: Optional[str] = None
    trace_id: Optional[str] = None
    request_payload: Optional[Dict[str, Any]] = None
    context: Optional[Dict[str, Any]] = None


class DTRResponse(BaseModel):
    correlation_id: str
    trace_id: str
    routing_engine: VendorEngine
    outcome_status: OutcomeStatus
    resolution: str
    normalized_payload: Optional[Dict[str, Any]] = None
    vendor_metadata: Dict[str, Any] = Field(default_factory=dict)


class OAuthValidationResult(BaseModel):
    is_valid: bool
    subject: Optional[str] = None
    error: Optional[str] = None
