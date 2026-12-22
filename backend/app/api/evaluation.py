from uuid import uuid4
import secrets

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.services.preferences import normalize_allergens
from app.database import get_db
from app.models.user import User
from app.schemas.auth import EvalTokenRequest
from app.security.password import hash_password
from app.security.jwt import create_access_token


router = APIRouter(
    prefix="/api/eval",
    tags=["Evaluation"]
)


@router.post("/token")
def generate_eval_token(
    request: EvalTokenRequest,
    db: Session = Depends(get_db)
):

    unique_id = uuid4().hex

    user = User(
        name="Evaluation User",
        email=f"eval-{unique_id}@example.com",
        password_hash=hash_password(
            secrets.token_urlsafe(32)
        ),
        city=request.city,
        address="Evaluation Address",
        diet=request.diet,
        allergens=normalize_allergens(request.allergens),
        budget=request.budget
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    return {
        "token": create_access_token(user.id)
    }