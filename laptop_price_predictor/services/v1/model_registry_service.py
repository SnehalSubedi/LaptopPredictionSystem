from typing import List, Optional

from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from laptop_price_predictor.models.db.model_version import ModelVersion
from laptop_price_predictor.models.model_registry_schema_model import ModelVersionCreateRequest
from laptop_price_predictor.repositories.postgres.model_version_repository import (
    model_version_repository,
)


class ModelRegistryService:
    def __init__(self):
        self.repo = model_version_repository

    def register(self, db: Session, payload: ModelVersionCreateRequest) -> ModelVersion:
        if self.repo.get_by_version(db, payload.version):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Model version '{payload.version}' already registered",
            )
        try:
            record = self.repo.create(
                db,
                version=payload.version,
                pkl_path=payload.pkl_path,
                algorithm=payload.algorithm,
                dataset_hash=payload.dataset_hash,
                rmse=payload.rmse,
                r2=payload.r2,
                notes=payload.notes,
                trained_at=payload.trained_at,
            )
        except IntegrityError:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Model version '{payload.version}' already registered",
            )

        if payload.activate:
            self.repo.set_active(db, record.id)
            db.refresh(record)
        return record

    def list_versions(self, db: Session, limit: int = 100) -> List[ModelVersion]:
        return self.repo.list_all(db, limit=limit)

    def get(self, db: Session, model_version_id: str) -> ModelVersion:
        record = self.repo.get(db, model_version_id)
        if not record:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Model version not found"
            )
        return record

    def get_active(self, db: Session) -> Optional[ModelVersion]:
        return self.repo.get_active(db)

    def activate(self, db: Session, model_version_id: str) -> ModelVersion:
        record = self.repo.set_active(db, model_version_id)
        if not record:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Model version not found"
            )
        return record

    def delete(self, db: Session, model_version_id: str) -> None:
        if not self.repo.delete(db, model_version_id):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Model version not found"
            )


model_registry_service = ModelRegistryService()
