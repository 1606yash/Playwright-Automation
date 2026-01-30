"""
Root conftest.py that imports fixtures from config.conftest.
This ensures pytest can discover the fixtures automatically.
"""
import sys
from pathlib import Path
from config.config import ADMIN_BASE_URL, ADMIN_USERNAME, ADMIN_PASSWORD

# Add project root to path
_project_root = Path(__file__).parent
if str(_project_root) not in sys.path:
    sys.path.insert(0, str(_project_root))

# Import all fixtures and functions from config.conftest
from config.conftest import *

async def perform_login(page):
    await page.goto(ADMIN_BASE_URL)

    await page.get_by_label("Email").fill(ADMIN_USERNAME)
    await page.get_by_label("Password").fill(ADMIN_PASSWORD)
    await page.get_by_role("button", name="Login").click()

    # ✅ Wait for dashboard readiness (NOT networkidle)
    await page.wait_for_url("**/admin/dashboard")
    await page.get_by_role("link", name="Leads").wait_for()
