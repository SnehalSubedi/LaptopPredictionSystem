from datetime import datetime, timezone
from typing import List, Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from laptop_price_predictor.models.db.user import ApiKey, User


class ApiKeyRepository:
    def create(
        self,
        db: Session,
        user_id: str,
        key_hash: str,
        key_prefix: str,
        label: Optional[str] = None,
    ) -> ApiKey:
        api_key = ApiKey(
            user_id=user_id,
            key_hash=key_hash,
            key_prefix=key_prefix,
            label=label,
        )
        db.add(api_key)
        db.commit()
        db.refresh(api_key)
        return api_key

    def list_for_user(self, db: Session, user_id: str) -> List[ApiKey]:
        stmt = select(ApiKey).where(ApiKey.user_id == user_id).order_by(ApiKey.created_at.desc())
        return list(db.execute(stmt).scalars().all())

    def resolve_user(self, db: Session, key_hash: str) -> Optional[User]:
        stmt = select(ApiKey).where(ApiKey.key_hash == key_hash, ApiKey.revoked_at.is_(None))
        api_key = db.execute(stmt).scalar_one_or_none()
        if not api_key:
            return None
        api_key.last_used_at = datetime.now(timezone.utc)
        db.commit()
        return api_key.user

    def revoke(self, db: Session, user_id: str, api_key_id: str) -> bool:
        api_key = db.get(ApiKey, api_key_id)
        if not api_key or api_key.user_id != user_id:
            return False
        if api_key.revoked_at is None:
            api_key.revoked_at = datetime.now(timezone.utc)
            db.commit()
        return True


api_key_repository = ApiKeyRepository()
