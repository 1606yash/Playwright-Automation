"""
Configuration file for JD Toyota Playwright tests.
All environment variables and test configuration should be defined here.
"""
import sys
from pathlib import Path
from dotenv import load_dotenv
import os
from faker import Faker

# Setup path to ensure config can be imported from subdirectories
# This adds the project root directory (JD_toyota) to sys.path if not already present
_project_root = Path(__file__).parent.parent
if str(_project_root) not in sys.path:
    sys.path.insert(0, str(_project_root))

# Load .env variables
load_dotenv()

# Admin login configuration
ADMIN_BASE_URL = os.getenv("ADMIN_BASE_URL")
ADMIN_USERNAME = os.getenv("ADMIN_USERNAME")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD")

# Faker instance for generating test data
fake = Faker()

# Image path for file uploads (exchange car images)
# Default to public folder in project root
PUBLIC_DIR = _project_root / "public"
DEFAULT_IMAGE_PATH = PUBLIC_DIR / "dummy.png"
DEFAULT_RECORDING_PATH = PUBLIC_DIR / "sample_recording.mp3"
EXCHANGE_CAR_IMAGE_PATH = os.getenv("EXCHANGE_CAR_IMAGE_PATH", str(DEFAULT_IMAGE_PATH))
RECORDING_PATH = os.getenv("RECORDING_PATH", str(DEFAULT_RECORDING_PATH))