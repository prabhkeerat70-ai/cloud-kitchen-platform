
from sqlalchemy.orm import Session

from app.repositories.user_repository import (
    get_user_by_id,
    get_user_by_email,
    create_user
)

from app.core.security import hash_password, verify_password


# Signup service
def register_user(db: Session, user_data):

    existing_user = get_user_by_email(db, user_data.email)

    if existing_user:
        raise ValueError("Email already registered")

    hashed_password = hash_password(user_data.password)

    new_user = create_user(
        db,
        {
            "full_name": user_data.full_name,
            "email": user_data.email,
            "hashed_password": hashed_password,
            "role": "end_user"
        }
    )

    return new_user


# Login service
def authenticate_user(db: Session, email: str, password: str):

    user = get_user_by_email(db, email)

    if not user:
        raise ValueError("Invalid email or password")

    if not verify_password(password, user.hashed_password):
        raise ValueError("Invalid email or password")

    if not user.is_active:
        raise ValueError("Account is inactive")

    return user


# Get active user using ID
def get_active_user_by_id(db: Session, user_id: int):

    user = get_user_by_id(db, user_id)

    if not user:
        raise ValueError("User not found")

    if not user.is_active:
        raise ValueError("Account is inactive")

    return user
