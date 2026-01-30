import pytest
from playwright.async_api import Page
import sys
from pathlib import Path
import allure

# Add project root to path
_project_root = Path(__file__).parent.parent.parent
if str(_project_root) not in sys.path:
    sys.path.insert(0, str(_project_root))

# Import from config module
from config.config import ADMIN_BASE_URL, ADMIN_USERNAME, ADMIN_PASSWORD, fake

@allure.epic("Authentication")
@allure.feature("Login")
@allure.description("This test verifies that the system correctly rejects login attempts with invalid credentials.")
@allure.severity(allure.severity_level.NORMAL)
@pytest.mark.asyncio
async def test_admin_login_negative(async_page: Page):
    """
    Test case for admin login functionality (async version) with negative scenario.
    """
    try:
        with allure.step("Navigate to login page"):
            await async_page.goto(ADMIN_BASE_URL)
            allure.attach(ADMIN_BASE_URL, "Login URL", allure.attachment_type.TEXT)

        with allure.step("Enter invalid credentials"):
            await async_page.fill("#normal_login_email_id", ADMIN_USERNAME)
            incorrect_password = fake.password()
            await async_page.fill("#normal_login_password", incorrect_password)
            allure.attach(f"Username: {ADMIN_USERNAME}\nPassword: {incorrect_password}", "Invalid Credentials", allure.attachment_type.TEXT)
            await async_page.click("button[type='submit']")

        with allure.step("Verify error message appears"):
            # Wait for error message to appear - try multiple possible selectors
            error_locator = async_page.locator(
                "div.ant-alert-message, "
                ".ant-alert-message, "
                "div[role='alert'], "
                ".ant-message, "
                ".error-message, "
                "[class*='error'], "
                "[class*='alert']"
            ).first
            
            # Wait for the error element to be visible
            await error_locator.wait_for(state="visible", timeout=10000)
            
            # Get the error message text
            error_message = await error_locator.text_content()
            allure.attach(error_message or "No error message found", "Error Message", allure.attachment_type.TEXT)
            
            # Assert that error message contains expected text (more flexible)
            assert error_message is not None, "Error message should be displayed"
            assert "invalid" in error_message.lower() or "credentials" in error_message.lower() or "incorrect" in error_message.lower(), \
                f"Expected error message about invalid credentials, but got: {error_message}"
    except Exception as e:
        try:
            screenshot = await async_page.screenshot()
            allure.attach(screenshot, "Failure Screenshot", allure.attachment_type.PNG)
        except:
            pass
        raise e

@allure.epic("Authentication")
@allure.feature("Login")
@allure.description("This test verifies successful login with valid admin credentials.")
@allure.severity(allure.severity_level.CRITICAL)
@pytest.mark.asyncio
async def test_admin_login(async_page: Page):
    """
    Test case for admin login functionality (async version) with positive scenario.
    """
    try:
        with allure.step("Navigate to login page"):
            await async_page.goto(ADMIN_BASE_URL)
            allure.attach(ADMIN_BASE_URL, "Login URL", allure.attachment_type.TEXT)

        with allure.step("Enter valid credentials"):
            await async_page.fill("#normal_login_email_id", ADMIN_USERNAME)
            await async_page.fill("#normal_login_password", ADMIN_PASSWORD)
            allure.attach(f"Username: {ADMIN_USERNAME}\nPassword: {ADMIN_PASSWORD}", "Valid Credentials", allure.attachment_type.TEXT)
            await async_page.click("button[type='submit']")

        with allure.step("Verify login was successful"):
            await async_page.wait_for_load_state("networkidle")
            title = await async_page.title()
            allure.attach(title, "Page Title", allure.attachment_type.TEXT)
            assert "Toyota" in title, "Login verification failed - title should contain 'Toyota'"
    except Exception as e:
        try:
            screenshot = await async_page.screenshot()
            allure.attach(screenshot, "Failure Screenshot", allure.attachment_type.PNG)
        except:
            pass
        raise e


