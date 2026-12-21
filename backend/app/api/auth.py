from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User

from app.schemas.auth import (
    RegisterRequest,
    LoginRequest,
    TokenResponse,
    UserResponse
)

from app.security.password import (
    hash_password,
    verify_password
)

from app.security.jwt import create_access_token
from app.security.dependencies import get_current_user


router = APIRouter(
    prefix="/api/auth",
    tags=["Authentication"]
)


@router.post(
    "/register",
    response_model=TokenResponse,
    status_code=201
)
def register(
    request: RegisterRequest,
    db: Session = Depends(get_db)
):

    email = request.email.lower()

    existing_user = db.scalar(
        select(User).where(User.email == email)
    )

    if existing_user:
        raise HTTPException(
            status_code=409,
            detail="Email already registered"
        )

    user = User(
        name=request.name,
        email=email,
        password_hash=hash_password(request.password),
        city=request.city,
        address=request.address,
        latitude=request.latitude,
        longitude=request.longitude,
        diet=request.diet,
        allergens=request.allergens,
        budget=request.budget
    )

    db.add(user)

    try:
        db.commit()

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Email already registered"
        )

    db.refresh(user)

    return TokenResponse(
        token=create_access_token(user.id)
    )


@router.post("/login", response_model=TokenResponse)
def login(
    request: LoginRequest,
    db: Session = Depends(get_db)
):

    user = db.scalar(
        select(User).where(
            User.email == request.email.lower()
        )
    )

    if user is None or not verify_password(
        request.password,
        user.password_hash
    ):

        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    return TokenResponse(
        token=create_access_token(user.id)
    )


@router.get("/me", response_model=UserResponse)
def get_profile(
    user: User = Depends(get_current_user)
):

    return user