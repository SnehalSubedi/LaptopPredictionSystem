from typing import List, Optional

from sqlalchemy import select, update
from sqlalchemy.orm import Session

from laptop_price_predictor.models.db.model_version import ModelVersion


class ModelVersionRepository:
    def create(self, db: Session, **fields) -> ModelVersion:
        record = ModelVersion(**fields)
        db.add(record)
        db.commit()
        db.refresh(record)
        return record

    def get(self, db: Session, model_version_id: str) -> Optional[ModelVersion]:
        return db.get(ModelVersion, model_version_id)

    def get_by_version(self, db: Session, version: str) -> Optional[ModelVersion]:
        stmt = select(ModelVersion).where(ModelVersion.version == version)
        return db.execute(stmt).scalar_one_or_none()

    def get_active(self, db: Session) -> Optional[ModelVersion]:
        stmt = select(ModelVersion).where(ModelVersion.is_active.is_(True)).limit(1)
        return db.execute(stmt).scalar_one_or_none()

    def list_all(self, db: Session, limit: int = 100) -> List[ModelVersion]:
        stmt = select(ModelVersion).order_by(ModelVersion.created_at.desc()).limit(limit)
        return list(db.execute(stmt).scalars().all())

    def set_active(self, db: Session, model_version_id: str) -> Optional[ModelVersion]:
        target = db.get(ModelVersion, model_version_id)
        if not target:
            return None
        db.execute(update(ModelVersion).values(is_active=False))
        target.is_active = True
        db.commit()
        db.refresh(target)
        return target

    def delete(self, db: Session, model_version_id: str) -> bool:
        target = db.get(ModelVersion, model_version_id)
        if not target:
            return False
        db.delete(target)
        db.commit()
        return True


model_version_repository = ModelVersionRepository()
