from typing import Optional

from pydantic import BaseModel, ConfigDict, Field

from enums import AnalysisStatus, AnalysisType


class BaseAnalysis(BaseModel):
    type: AnalysisType = Field(AnalysisType.FINAL)
    status: AnalysisStatus = Field(AnalysisStatus.PENDING)
    score: Optional[int] = Field(None, ge=0, le=100)
    model: Optional[str] = Field(None, max_length=255)
    rubric_version: Optional[str] = Field(None, max_length=50)

    model_config = ConfigDict(from_attributes=True)


class CreateAnalysis(BaseAnalysis):
    ticket_id: int = Field(..., gt=0)


class UpdateAnalysis(BaseModel):
    type: Optional[AnalysisType] = None
    status: Optional[AnalysisStatus] = None
    score: Optional[int] = Field(None, ge=0, le=100)
    model: Optional[str] = Field(None, max_length=255)
    rubric_version: Optional[str] = Field(None, max_length=50)

    model_config = ConfigDict(from_attributes=True)
