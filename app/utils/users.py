from sqlmodel import Session,select
from app.db.database import engine
from app.models.db_models import User
import logging 

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)

def get_user_profile(user_id: str) -> User:
    """
    Fetch user profile from DB using user_id
    """
    with Session(engine) as session:
        statement = select(User).where(User.user_id == user_id)
        user = session.exec(statement).first()

        if not user:
            logger.error(f"User {user_id} not found in DB!")
            return None
        return user
    

