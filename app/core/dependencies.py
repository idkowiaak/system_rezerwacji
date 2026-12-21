from fastapi.security import OAuth2PasswordBearer
from fastapi import Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.core.security import decode_access_token
from app.models import UserRole
from app.models.user import User
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

def get_current_user(db:Session = Depends(get_db), token:str = Depends(oauth2_scheme)) -> User:
    payload = decode_access_token(token)
    if payload is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Nieprawidłowy lub wygasły token", headers={"WWW-Authenticate": "Bearer"})
    sub=payload.get("sub")
    if sub is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Nieprawidłowy lub wygasły token", headers={"WWW-Authenticate": "Bearer"})
    try:
        user_id = int(sub)
    except ValueError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Nieprawidłowy lub wygasły token", headers={"WWW-Authenticate": "Bearer"})
    user = db.query(User).filter(User.id == user_id).first()
    if(
        not user
        or not user.is_active
    ):
        raise HTTPException( status_code=status.HTTP_401_UNAUTHORIZED,

        )
    return user
def require_organizer(current_user: User = Depends(get_current_user)):
    if current_user.role != UserRole.organizer:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Brak uprawnien - wymaga role organizatora")
    return current_user

def require_fan(current_user: User = Depends(get_current_user)):
    if current_user.role != UserRole.fan:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Brak uprawnien - wymaga role fan")
    return current_user

