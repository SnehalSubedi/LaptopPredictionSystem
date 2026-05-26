from typing import List

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from laptop_price_predictor.core.postgres_config import get_db
from laptop_price_predictor.core.security import get_current_user
from laptop_price_predictor.models.auth_schema_model import (
    ApiKeyCreatedResponse,
    ApiKeyCreateRequest,
    ApiKeyResponse,
    LoginHistoryResponse,
    LoginRequest,
    SignupRequest,
    TokenResponse,
    UserResponse,
)
from laptop_price_predictor.models.db.user import User
from laptop_price_predictor.repositories.postgres.api_key_repository import api_key_repository
from laptop_price_predictor.repositories.postgres.login_history_repository import (
    login_history_repository,
)
from laptop_price_predictor.services.v1.auth_service import auth_service


router = APIRouter()


def _client_ip(request: Request) -> str:
    return request.client.host if request.client else "unknown"


@router.post("/signup", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def signup(payload: SignupRequest, db: Session = Depends(get_db)):
    user = auth_service.signup(
        db, email=payload.email, password=payload.password, full_name=payload.full_name
    )
    return user


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest, request: Request, db: Session = Depends(get_db)):
    _user, token, expires_in = auth_service.login(
        db,
        email=payload.email,
        password=payload.password,
        ip_address=_client_ip(request),
        user_agent=request.headers.get("user-agent"),
    )
    return TokenResponse(access_token=token, expires_in=expires_in)


@router.get("/me", response_model=UserResponse)
def me(user: User = Depends(get_current_user)):
    return user


@router.post(
    "/api-keys",
    response_model=ApiKeyCreatedResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_api_key(
    payload: ApiKeyCreateRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    record, plaintext = auth_service.create_api_key(db, user, label=payload.label)
    return ApiKeyCreatedResponse(
        id=record.id,
        label=record.label,
        api_key=plaintext,
        key_prefix=record.key_prefix,
        created_at=record.created_at,
    )


@router.get("/api-keys", response_model=List[ApiKeyResponse])
def list_api_keys(
    db: Session = Depends(get_db), user: User = Depends(get_current_user)
):
    return api_key_repository.list_for_user(db, user.id)


@router.delete("/api-keys/{api_key_id}", status_code=status.HTTP_204_NO_CONTENT)
def revoke_api_key(
    api_key_id: str,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    if not api_key_repository.revoke(db, user.id, api_key_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="API key not found")
    return None


@router.get("/login-history", response_model=List[LoginHistoryResponse])
def login_history(
    limit: int = 50,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    return login_history_repository.list_for_user(db, user.id, limit=limit)
