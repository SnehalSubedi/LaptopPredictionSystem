from typing import List, Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from laptop_price_predictor.models.db.user import LoginHistory


class LoginHistoryRepository:
    def record(
        self,
        db: Session,
        user_id: str,
        ip_address: Optional[str],
        user_agent: Optional[str],
        success: bool = True,
    ) -> LoginHistory:
        entry = LoginHistory(
            user_id=user_id,
            ip_address=ip_address,
            user_agent=user_agent,
            success=success,
        )
        db.add(entry)
        db.commit()
        db.refresh(entry)
        return entry

    def list_for_user(self, db: Session, user_id: str, limit: int = 50) -> List[LoginHistory]:
        stmt = (
            select(LoginHistory)
            .where(LoginHistory.user_id == user_id)
            .order_by(LoginHistory.occurred_at.desc())
            .limit(limit)
        )
        return list(db.execute(stmt).scalars().all())


login_history_repository = LoginHistoryRepository()
