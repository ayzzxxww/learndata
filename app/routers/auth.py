from fastapi import APIRouter, Depends, HTTPException
from app.schemas.auth import Register, Login, UserOut, TokenOut
from app.services import auth_service
from app.core.security import create_token
from app.dependencies import get_current_user

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post("/register", response_model=UserOut, status_code=201)
def register(payload: Register):
    return auth_service.register(payload)

@router.post("/login", response_model=TokenOut)
def login(payload: Login):
    user = auth_service.authenticate(payload.email, payload.password.get_secret_value())
    if user is None:
        raise HTTPException(401, "Incorrect email or password", headers={"WWW-Authenticate": "Bearer"})
    return create_token(user["id"])

@router.get("/me", response_model=UserOut)
def me(user=Depends(get_current_user)):
    return user
