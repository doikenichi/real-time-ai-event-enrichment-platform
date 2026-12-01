from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field


class CameraDetection(BaseModel):
    model_config = {"extra": "forbid", "frozen": True}

    event_id: UUID
    camera_id: str
    label: str
    confidence: float = Field(ge=0, le=1)
    observed_at: datetime
