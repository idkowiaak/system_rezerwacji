import httpx
from fastapi import APIRouter, Depends, HTTPException, status,Request
from fastapi.responses import RedirectResponse
import secrets
from urllib.parse import urlencode
from fastapi.security import OAuth2PasswordRequestForm
from app.models import User, AuthProvider
from app.core.security import hash_password, verify_password, create_access_token
from app.core.config import Settings, settings
from app.models.user import UserRole
from app.schemas.auth import Token
from app.schemas.user import UserRead, UserCreate
from sqlalchemy.orm import Session
from sqlalchemy import or_
from app.db.session import get_db
from app.core.dependencies import require_organizer, require_fan, get_current_user, oauth2_scheme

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

@router.get("/google/login")
def google_login(role: UserRole = UserRole.fan):
    state = secrets.token_urlsafe()
    params = {
        "client_id":settings.GOOGLE_CLIENT_ID,
        "redirect_uri":settings.GOOGLE_REDIRECT_URI,
        "response_type":"code",
        "scope":"openid email profile",
        "state": state,
    }
    url = f"https://accounts.google.com/o/oauth2/v2/auth?{urlencode(params)}"
    response= RedirectResponse(url=url)
    response.set_cookie(key="oauth_state", value=state, httponly=True, samesite="lax")
    response.set_cookie(key="oauth_role", value=role.value, httponly=True, samesite="lax")
    return response

@router.get("/google/callback")
def google_callback(request: Request, code:str, state:str, db:Session= Depends(get_db)):
    saved_state = request.cookies.get("oauth_state")
    saved_role = request.cookies.get("oauth_role")
    if not saved_state or not secrets.compare_digest(saved_state, state):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid state")
    token_response = httpx.post(
        "https://oauth2.googleapis.com/token",
        data={
            "code": code,
            "client_id": settings.GOOGLE_CLIENT_ID,
            "client_secret": settings.GOOGLE_CLIENT_SECRET,
            "redirect_uri": settings.GOOGLE_REDIRECT_URI,
            "grant_type":"authorization_code",
        },
    )
    if token_response.status_code != 200:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Failed to exchage code for token")
    google_access_token = token_response.json().get("access_token")
    if not google_access_token:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Missing accesss token")
    userinfo_response= httpx.get("https://www.googleapis.com/oauth2/v3/userinfo",
    headers={"Authorization": f"Bearer {google_access_token}"},)
    if userinfo_response.status_code != 200:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Failed to fetch user info")
    userinfo = userinfo_response.json()
    sub = userinfo.get("sub")
    email = userinfo.get("email").lower()
    name = userinfo.get("name")
    email_verified = userinfo.get("email_verified")
    if not email_verified or not sub or not email:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email not verified")
    user_valid = db.query(User).filter(User.google_sub == sub).first()
    email_valid = db.query(User).filter(User.email == email).first()
    user = user_valid or email_valid
    if user:
        if not user.google_sub:
            user.google_sub = sub
            db.commit()
            db.refresh(user)
    else:
        user = User(
            email = email,
            display_name = name or email,
            hashed_password = None,
            auth_provider = AuthProvider.google,
            google_sub = sub,
            role = UserRole(saved_role or "fan"),
        )
        db.add(user)
        db.commit()
        db.refresh(user)
    access_token = create_access_token(subject=str(user.id),role=user.role.value)
    return {"access_token": access_token, "token_type": "bearer"}

