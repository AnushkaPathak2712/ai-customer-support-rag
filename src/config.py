import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    mistral_api_key = os.getenv("MISTRAL_API_KEY")
    debug = os.getenv("DEBUG", "False").lower() == "true"

settings = Settings()