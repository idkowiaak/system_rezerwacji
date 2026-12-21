from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from app.models import User, AuthProvider
from app.core.security import hash_password, verify_password, create_access_token
from app.schemas.auth import Token
from app.schemas.user import UserRead, UserCreate
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.core.dependencies import require_organizer, require_fan, get_current_user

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

@router.post("/login", response_model=Token)
def auth_login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    normalized_email = form_data.username.lower()
    user = db.query(User).filter(User.email == normalized_email).first()

    if(
        not user
        or not user.is_active
        or not user.hashed_password
        or not verify_password(form_data.password, user.hashed_password)
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Nieprawidłowy e-mail lub hasło",
            headers={"WWW-Authenticate": "Bearer"}
        )
    access_token = create_access_token(subject=str(user.id),role=user.role.value)
    return {"access_token": access_token, "token_type": "bearer"}

@router.get("/check-organizer")
def check_organizer(current_user:User =  Depends(require_organizer)):
    return {"Ok": True, "email": current_user.email}

@router.get("/check-fan")
def check_fan(current_user:User =  Depends(require_fan)):
    return {"Ok": True, "email": current_user.email}
