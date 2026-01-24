from sqlmodel import Session, select
from app.db.database import engine
from app.models.db_models import User
from passlib.context import CryptContext
import jwt
from datetime import datetime, timedelta
from fastapi import HTTPException

SECRET_KEY = "MY_SUPER_SECRET_KEY"
ALGORITHM = "HS256"
pwd_context = CryptContext(
    schemes=["argon2"],
    deprecated="auto"
)


class AuthService:


    def hash_password(self, password: str):
        return pwd_context.hash(password)

    def verify_password(self, password: str, hashed: str):
         return pwd_context.verify(password, hashed)

    def create_token(self, user_id: str):
        payload = {"user_id": user_id, "exp": datetime.utcnow() + timedelta(days=7)}
        return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)

    def signup(self,fullName:str, email: str, password: str):
        with Session(engine) as session:
            # Check if user exists
            print("fullName",fullName,email,password)
            stmt = select(User).where(User.email == email)
            existing = session.exec(stmt).first()

            if existing:
                raise HTTPException(status_code=400, detail="User already exists")

            hashed = self.hash_password(password)
            user = User(fullName=fullName, email=email, password=hashed)

            session.add(user)
            session.commit()
            session.refresh(user)  

            token = self.create_token(user.user_id)

            return {"user_id": user.user_id,"fullName": user.fullName, "email": user.email, "token": token}

    def login(self, email: str, password: str):
        with Session(engine) as session:
            stmt = select(User).where(User.email == email)
            user = session.exec(stmt).first()

            if not user:
                raise HTTPException(status_code=400, detail="Invalid email or password")

            if not self.verify_password(password, user.password):
                raise HTTPException(status_code=400, detail="Invalid email or password")

            token = self.create_token(user.user_id)

            return {"user_id": user.user_id, "email": user.email, "token": token}


auth_service = AuthService()
