from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from laptop_price_predictor.core.postgres_config import get_db
from laptop_price_predictor.core.security import get_current_admin, get_current_user
from laptop_price_predictor.models.db.user import User
from laptop_price_predictor.models.model_registry_schema_model import (
    ModelVersionCreateRequest,
    ModelVersionResponse,
)
from laptop_price_predictor.services.v1.model_registry_service import model_registry_service


router = APIRouter()


@router.post("/", response_model=ModelVersionResponse, status_code=status.HTTP_201_CREATED)
def register_model_version(
    payload: ModelVersionCreateRequest,
    db: Session = Depends(get_db),
    _admin: User = Depends(get_current_admin),
):
    return model_registry_service.register(db, payload)


@router.get("/", response_model=List[ModelVersionResponse])
def list_model_versions(
    limit: int = 100,
    db: Session = Depends(get_db),
    _user: User = Depends(get_current_user),
):
    return model_registry_service.list_versions(db, limit=limit)


@router.get("/active", response_model=ModelVersionResponse)
def get_active_model_version(
    db: Session = Depends(get_db),
    _user: User = Depends(get_current_user),
):
    record = model_registry_service.get_active(db)
    if not record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="No active model version"
        )
    return record


@router.get("/{model_version_id}", response_model=ModelVersionResponse)
def get_model_version(
    model_version_id: str,
    db: Session = Depends(get_db),
    _user: User = Depends(get_current_user),
):
    return model_registry_service.get(db, model_version_id)


@router.put("/{model_version_id}/activate", response_model=ModelVersionResponse)
def activate_model_version(
    model_version_id: str,
    db: Session = Depends(get_db),
    _admin: User = Depends(get_current_admin),
):
    return model_registry_service.activate(db, model_version_id)


@router.delete("/{model_version_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_model_version(
    model_version_id: str,
    db: Session = Depends(get_db),
    _admin: User = Depends(get_current_admin),
):
    model_registry_service.delete(db, model_version_id)
    return None
