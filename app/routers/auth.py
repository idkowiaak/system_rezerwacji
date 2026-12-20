from fastapi import APIRouter, Depends, HTTPException, status
from app.models import User, AuthProvider
from app.core.security import hash_password
from app.schemas.user import UserRead, UserCreate
from sqlalchemy.orm import Session
from app.db.session import get_db
router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/register", status_code=201, response_model=UserRead)
def auth_register(user_in: UserCreate, db:Session= Depends(get_db)):
    normalized_email = user_in.email.lower()
    existing_user = db.query(User).filter(User.email == normalized_email).first()
    if existing_user:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email already registered")
    hashed_pw = hash_password(user_in.password)
    new_user = User(
        email = normalized_email,
        display_name=user_in.display_name,
        hashed_password = hashed_pw,
        role = user_in.role,
        auth_provider= AuthProvider.local
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user