from typing import Any, Dict, List, Optional

from pydantic import BaseModel, ConfigDict, Field


class BaseAnalysisCriterion(BaseModel):
    criterion: str = Field(..., max_length=100)
    score: int = Field(..., ge=0)
    comment: Optional[str] = None
    evidence: Optional[Dict[str, Any] | List[Any]] = None

    model_config = ConfigDict(from_attributes=True)


class CreateAnalysisCriterion(BaseAnalysisCriterion):
    analysis_id: int = Field(..., gt=0)


class UpdateAnalysisCriterion(BaseModel):
    criterion: Optional[str] = Field(None, max_length=100)
    score: Optional[int] = Field(None, ge=0)
    comment: Optional[str] = None
    evidence: Optional[Dict[str, Any] | List[Any]] = None

    model_config = ConfigDict(from_attributes=True)
