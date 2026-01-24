from pydantic import BaseModel, EmailStr


class UserCreate(BaseModel):
    fullName: str
    email: EmailStr
    password: str


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    user_id: str
    email: str
    token: str

class UserLogoutResponse(BaseModel):
    message:str
