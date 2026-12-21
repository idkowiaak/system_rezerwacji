from fastapi import APIRouter, Depends
from app.core.dependencies import User, get_current_user
from app.schemas.user import UserRead
router = APIRouter()

@router.get("/users/me", response_model=UserRead)
def read_user(current_user:User = Depends(get_current_user)):
    return current_user