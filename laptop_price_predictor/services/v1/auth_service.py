from typing import Optional, Tuple

from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from laptop_price_predictor.core.config import settings
from laptop_price_predictor.core.security import (
    create_access_token,
    generate_api_key,
    hash_api_key,
    hash_password,
    verify_password,
)
from laptop_price_predictor.models.db.user import ApiKey, User
from laptop_price_predictor.repositories.postgres.api_key_repository import api_key_repository
from laptop_price_predictor.repositories.postgres.login_history_repository import (
    login_history_repository,
)
from laptop_price_predictor.repositories.postgres.user_repository import user_repository


class AuthService:
    def __init__(self):
        self.users = user_repository
        self.api_keys = api_key_repository
        self.history = login_history_repository

    def signup(
        self,
        db: Session,
        email: str,
        password: str,
        full_name: Optional[str] = None,
    ) -> User:
        if self.users.get_by_email(db, email):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Email already registered",
            )
        try:
            return self.users.create(
                db,
                email=email,
                password_hash=hash_password(password),
                full_name=full_name,
            )
        except IntegrityError:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Email already registered",
            )

    def login(
        self,
        db: Session,
        email: str,
        password: str,
        ip_address: Optional[str],
        user_agent: Optional[str],
    ) -> Tuple[User, str, int]:
        user = self.users.get_by_email(db, email)
        if not user or not verify_password(password, user.password_hash):
            if user:
                self.history.record(db, user.id, ip_address, user_agent, success=False)
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password",
            )
        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN, detail="User is disabled"
            )

        token = create_access_token(subject=user.id, extra={"role": user.role})
        expires_in = settings.jwt_expire_minutes * 60
        self.history.record(db, user.id, ip_address, user_agent, success=True)
        return user, token, expires_in

    def create_api_key(
        self, db: Session, user: User, label: Optional[str] = None
    ) -> Tuple[ApiKey, str]:
        plaintext = generate_api_key()
        record = self.api_keys.create(
            db,
            user_id=user.id,
            key_hash=hash_api_key(plaintext),
            key_prefix=plaintext[:12],
            label=label,
        )
        return record, plaintext


auth_service = AuthService()
