import pytest
import random
import string
from playwright.async_api import Page
from config.conftest import perform_login, select_ant_option, select_date_picker, select_menu_item
from config.logger import logger
from config.config import fake
import allure

@allure.epic("Stock Management")
@allure.feature("Add Chassis")
@allure.description("This test verifies the functionality of adding a new chassis number with vehicle details, pricing, and location information.")
@allure.severity(allure.severity_level.CRITICAL)
@pytest.mark.asyncio
async def test_add_chassis_number(async_page: Page):
    """
    Test case for add chassis number functionality.
    """
    try:
        with allure.step("Login to the application"):
            await perform_login(async_page)
        await async_page.wait_for_load_state("networkidle")
        await async_page.wait_for_timeout(800)

        with allure.step("Navigate to Stock page"):
            await select_menu_item(async_page, "Stock")

        with allure.step("Click Add Chassis button"):
            add_new_lead = async_page.get_by_text("Add Chassis")
            await add_new_lead.click()
            await async_page.wait_for_timeout(800)

        with allure.step("Fill Chassis and Vehicle Details"):
            # Fill Chassis Number
            chassis_number = async_page.get_by_label("Chassis Number")
            chassis = ''.join(random.choices(string.ascii_uppercase + string.digits, k=17))
            await chassis_number.fill(chassis)
            allure.attach(chassis, "Chassis Number", allure.attachment_type.TEXT)
            await chassis_number.press("Tab")

            # Fill Stock Status
            stock_status = await select_ant_option(async_page, "Stock Status")
            await async_page.wait_for_timeout(500)

            await select_ant_option(async_page, "Model")
            await async_page.wait_for_timeout(1000)
            await select_ant_option(async_page, "Variant")
            await async_page.wait_for_timeout(1000)
            await select_ant_option(async_page, "Colour")
            await async_page.wait_for_timeout(1000)
            await select_ant_option(async_page, "Fuel Type")
            await async_page.wait_for_timeout(1000)
            await select_ant_option(async_page, "Seater")
            await async_page.wait_for_timeout(1000)

            # TKM Price
            tkm_price = async_page.get_by_label("TKM Price")
            price = str(fake.random_number(digits=6, fix_len=True))
            await tkm_price.fill(price)
            allure.attach(price, "TKM Price", allure.attachment_type.TEXT)
            await tkm_price.press("Tab")

        with allure.step("Fill Date Information"):
            # WDDP Date
            await select_date_picker(async_page, "WDDP Date")

            # OEM Invoice Date
            await select_date_picker(async_page, "OEM Invoice Date")

        with allure.step("Select Physical Location"):
            # Physical Location
            await select_ant_option(async_page, "Physical Location")

        with allure.step("Submit the chassis form"):
            # submit - use button role to avoid matching other elements containing "Add"
            submit = async_page.get_by_role("button", name="Save")
            await submit.wait_for(state="visible", timeout=5000)
            await submit.click()
            
            # Wait for form submission to complete
            await async_page.wait_for_load_state("networkidle")
            await async_page.wait_for_timeout(1000)
            logger.info("Chassis number added successfully")
            allure.attach("Chassis form submitted successfully", "Submission Status", allure.attachment_type.TEXT)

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