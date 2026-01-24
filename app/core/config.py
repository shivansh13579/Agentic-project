import os
from dotenv import load_dotenv


class Settings:
    def __init__(self):
        # Load .env file
        load_dotenv()

        # Read environment variable
        self.OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

        if not self.OPENAI_API_KEY:
            raise ValueError("OPENAI_API_KEY not found in environment variables")


# Create global settings object
settings = Settings()
