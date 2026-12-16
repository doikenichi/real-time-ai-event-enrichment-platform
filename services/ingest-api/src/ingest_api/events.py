from typing import Literal
from uuid import UUID

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field


class CameraDetection(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    event_id: UUID
    camera_id: str = Field(min_length=1, max_length=64)
    label: Literal["person", "vehicle", "animal", "package"]
    confidence: float = Field(ge=0, le=1)
    observed_at: AwareDatetime


class EventAccepted(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    event_id: UUID
