from fastapi import APIRouter, Depends, HTTPException, status, Response
from sqlalchemy.orm import Session

from app.infrastructure.database import get_db
from app.schemas.user import UserCreate, UserResponse, LoginRequest, LoginResponse
from app.services.auth_service import register_user, authenticate_user


from fastapi import Cookie
from app.services.auth_service import get_active_user_by_id
from app.core.security import decode_token

from app.core.security import (
    create_access_token,
    create_refresh_token
)

router = APIRouter()


# Signup API
@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED
)
def signup(
    user_data: UserCreate,
    db: Session = Depends(get_db)
):
    try:
        return register_user(db, user_data)

    except ValueError as error:
        raise HTTPException(
            status_code=409,
            detail=str(error)
        )


# Login API
@router.post(
    "/login",
    response_model=LoginResponse,
    status_code=status.HTTP_200_OK
)
def login(
    login_data: LoginRequest,
    response: Response,
    db: Session = Depends(get_db)
):
    try:
        # Verify user credentials
        user = authenticate_user(
            db,
            login_data.email,
            login_data.password
        )

        # Generate JWT tokens
        access_token = create_access_token(user.id)
        refresh_token = create_refresh_token(user.id)

        # Store refresh token in HttpOnly cookie
        response.set_cookie(
            key="refresh_token",
            value=refresh_token,
            httponly=True,
            secure=False,  # True in HTTPS production
            samesite="lax",
            max_age=7 * 24 * 60 * 60,
            path="/api/v1/auth"
        )

        return {
            "access_token": access_token,
            "token_type": "bearer",
            "user": user
        }

    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )

@router.post("/refresh")
def refresh_access_token(
    refresh_token: str = Cookie(default=None),
    db: Session = Depends(get_db)
):

    if not refresh_token:
        raise HTTPException(
            status_code=401,
            detail="Refresh token missing"
        )

    try:
        payload = decode_token(refresh_token)

        if payload.get("type") != "refresh":
            raise HTTPException(
                status_code=401,
                detail="Invalid token type"
            )

        user_id = int(payload["sub"])

        user = get_active_user_by_id(db, user_id)

        new_access_token = create_access_token(user.id)

        return {
            "access_token": new_access_token,
            "token_type": "bearer"
        }

    except (ValueError, KeyError, TypeError):
        raise HTTPException(
            status_code=401,
            detail="Invalid refresh token"
        )

    except Exception:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired refresh token"
        )