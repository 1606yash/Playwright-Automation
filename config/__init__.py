from faker import Faker
from dotenv import load_dotenv
import os

# Load .env variables
load_dotenv()

ADMIN_BASE_URL = os.getenv("ADMIN_BASE_URL")
ADMIN_USERNAME = os.getenv("ADMIN_USERNAME")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD")

fake = Faker()