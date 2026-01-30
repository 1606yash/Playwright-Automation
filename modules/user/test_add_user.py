from playwright.async_api import Page
import pytest
import random
import string
from config.config import fake
from config.conftest import perform_login,select_menu_item, select_ant_option
from config.logger import logger
import allure

@allure.epic("User Management")
@allure.feature("Add User")
@allure.description("This test verifies the functionality of adding a new user with fake data including personal information, role assignment, and location details.")
@allure.severity(allure.severity_level.CRITICAL)
@pytest.mark.asyncio
async def test_add_user(async_page: Page):
    """
    Test case for adding a new user with fake data.
    """
    try:
        with allure.step("Login to the application"):
            await perform_login(async_page)
        await async_page.wait_for_load_state("networkidle")
        await async_page.wait_for_timeout(800)

        with allure.step("Navigate to Users page"):
            await select_menu_item(async_page, "Users")

        with allure.step("Click New User button"):
            add_new_user = async_page.get_by_text("New User")
            await add_new_user.click()
            await async_page.wait_for_load_state("networkidle")
            await async_page.wait_for_timeout(800)

        with allure.step("Fill User Basic Information"):
            # Fill Full Name
            full_name = async_page.get_by_label("Name")
            name = fake.name()
            await full_name.fill(name)
            allure.attach(name, "Full Name", allure.attachment_type.TEXT)
            await full_name.press("Tab")

            # Fill Employee Code
            emp_code = async_page.get_by_label("Employee Code")
            employee_code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=10))
            await emp_code.fill(employee_code)
            allure.attach(employee_code, "Employee Code", allure.attachment_type.TEXT)
            await emp_code.press("Tab")

            # Fill Contact Number
            phone_no = async_page.get_by_label("Contact Number")
            contact = str(fake.random_number(digits=10, fix_len=True))
            await phone_no.fill(contact)
            allure.attach(contact, "Contact Number", allure.attachment_type.TEXT)
            await phone_no.press("Tab")

            # Fill Email
            email = async_page.get_by_label("Email")
            email_value = fake.email()
            await email.fill(email_value)
            allure.attach(email_value, "Email", allure.attachment_type.TEXT)
            await email.press("Tab")

        with allure.step("Assign Role and Location"):
            # Select Role
            role = await select_ant_option(async_page, "Role",value="Sales Officer")
            await async_page.wait_for_timeout(1000)

            # select state
            state = await select_ant_option(async_page, "State", value="Chhattisgarh")
            await async_page.wait_for_load_state("networkidle")
            await async_page.wait_for_timeout(500)

            # select territoy
            territory = await select_ant_option(async_page, "Territory")
            await async_page.wait_for_load_state("networkidle")
            await async_page.wait_for_timeout(1500)

            # select area
            area = await select_ant_option(async_page, "Area")
            await async_page.wait_for_timeout(1000)

            # select reporting manager
            reporting_manager = await select_ant_option(async_page, "Reporting Manager")
            await async_page.wait_for_timeout(1000)

        with allure.step("Submit the user form"):
            # submit - use button role to avoid matching other elements containing "Save"
            submit = async_page.get_by_role("button", name="Save")
            await submit.wait_for(state="visible", timeout=5000)
            await submit.click()
            
            # Wait for form submission to complete
            await async_page.wait_for_load_state("networkidle")
            await async_page.wait_for_timeout(1000)
            logger.info("User added successfully")
            allure.attach("User form submitted successfully", "Submission Status", allure.attachment_type.TEXT)
        
    except Exception as e:
        logger.error(f"Error: {e}")
        try:
            screenshot = await async_page.screenshot()
            allure.attach(screenshot, "Failure Screenshot", allure.attachment_type.PNG)
        except:
            pass
        try:
            html = await async_page.content()
            allure.attach(html, "Page HTML", allure.attachment_type.HTML)
        except:
            pass
        raise e