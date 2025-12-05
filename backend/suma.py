import os
from dotenv import load_dotenv

load_dotenv()  # Load variables from .env

SECRET_KEY = os.getenv("SECRET_KEY")
API_KEY = os.getenv("API_KEY")
jwt_exp = os.getenv("JWT_EXPIRATION_MINUTES")

if jwt_exp is None:
    raise ValueError("JWT_EXPIRATION_MINUTES not found in environment variables")
else:
    JWT_EXPIRATION_MINUTES = int(jwt_exp)

print(SECRET_KEY, API_KEY, JWT_EXPIRATION_MINUTES)
