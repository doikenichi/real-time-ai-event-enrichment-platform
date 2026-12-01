from pydantic import BaseModel, Field


class CameraDetection(BaseModel):
    model_config = {"extra": "forbid", "frozen": True}

    event_id: str = Field(uuid)
    camera_id: str = Field(min_length=1)
    label: str = Field()
    confidendce: float = Field(float)
    observed_at: timestamp = Field(timestamp)
    # ... 3 more fields with their own constraints
