from fastapi import APIRouter
from app.models.userSchemas import UserCreate, UserLogin, UserResponse,UserLogoutResponse
from app.services.auth_service import auth_service

router = APIRouter()


@router.post("/signup", response_model=UserResponse)
def signup(payload: UserCreate):
    print("payload",payload)
    return auth_service.signup(payload.fullName, payload.email, payload.password)


@router.post("/login", response_model=UserResponse)
def login(payload: UserLogin):
    print("paylod",payload)
    return auth_service.login(payload.email, payload.password)


