from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class ModelVersionCreateRequest(BaseModel):
    version: str = Field(..., min_length=1, max_length=64)
    pkl_path: str = Field(..., min_length=1, max_length=512)
    algorithm: Optional[str] = Field(None, max_length=64)
    dataset_hash: Optional[str] = Field(None, max_length=128)
    rmse: Optional[float] = None
    r2: Optional[float] = None
    notes: Optional[str] = None
    trained_at: Optional[datetime] = None
    activate: bool = False


class ModelVersionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    version: str
    algorithm: Optional[str] = None
    pkl_path: str
    dataset_hash: Optional[str] = None
    rmse: Optional[float] = None
    r2: Optional[float] = None
    notes: Optional[str] = None
    trained_at: Optional[datetime] = None
    is_active: bool
    created_at: datetime
