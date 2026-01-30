from playwright.async_api import Page
import pytest
import random
from config.conftest import perform_login, select_date_picker, select_ant_option, select_menu_item
from config.logger import logger
from config.config import fake
import allure

@allure.epic("Master")
@allure.feature("Target Master")
@allure.description("This test verifies the functionality of updating target master data with various target values for different categories.")
@allure.severity(allure.severity_level.CRITICAL)
@pytest.mark.asyncio
async def test_update_target_master(async_page: Page):
    try:
        with allure.step("Login to the application"):
            await perform_login(async_page)
        await async_page.wait_for_load_state("networkidle")
        await async_page.wait_for_timeout(800)

        with allure.step("Navigate to Masters > Target page"):
            await select_menu_item(async_page, "Masters", "Target")

        with allure.step("Select Model"):
            # Wait for the form to be ready - wait for Model label to be visible
            model_label = async_page.locator("label:has-text('Model')")
            await model_label.wait_for(state="visible", timeout=15000)
            await async_page.wait_for_timeout(500)
            
            # Wait for Model combobox to be available and click it directly
            model_combobox = async_page.locator(".ant-form-item:has(label:has-text('Model')) .ant-select-selector")
            await model_combobox.wait_for(state="visible", timeout=15000)
            await model_combobox.scroll_into_view_if_needed()
            await async_page.wait_for_timeout(500)
            
            # Click the Model selector to open dropdown
            await model_combobox.click()
            await async_page.wait_for_timeout(500)
            
            # Select first option from dropdown
            model_option = async_page.locator(".ant-select-dropdown:visible .ant-select-item").first
            await model_option.wait_for(state="visible", timeout=5000)
            await model_option.click()
            await async_page.wait_for_timeout(1500)

        with allure.step("Fill Target Values"):
            target_values = {}
            
            # Test Drive
            test_drive = async_page.get_by_label("Test Drive").first
            test_drive_value = str(random.randint(1, 100))
            await test_drive.fill(test_drive_value)
            target_values["Test Drive"] = test_drive_value
            await test_drive.press("Tab")
            await async_page.wait_for_timeout(500)

            # Home Visit
            home_visit = async_page.get_by_label("Home Visit").first
            home_visit_value = str(random.randint(1, 100))
            await home_visit.fill(home_visit_value)
            target_values["Home Visit"] = home_visit_value
            await home_visit.press("Tab")
            await async_page.wait_for_timeout(500)

            # Exchange
            exchange = async_page.get_by_label("Exchange").first
            exchange_value = str(random.randint(1, 100))
            await exchange.fill(exchange_value)
            target_values["Exchange"] = exchange_value
            await exchange.press("Tab")
            await async_page.wait_for_timeout(500)

            # Booking
            booking = async_page.get_by_label("Booking").first
            booking_value = str(random.randint(1, 100))
            await booking.fill(booking_value)
            target_values["Booking"] = booking_value
            await booking.press("Tab")
            await async_page.wait_for_timeout(500)

            # Retail
            retail = async_page.get_by_label("Retail").first
            retail_value = str(random.randint(1, 100))
            await retail.fill(retail_value)
            target_values["Retail"] = retail_value
            await retail.press("Tab")
            await async_page.wait_for_timeout(500)

            # Valuation
            valuation = async_page.get_by_label("Valuation").first
            valuation_value = str(random.randint(1, 100))
            await valuation.fill(valuation_value)
            target_values["Valuation"] = valuation_value
            await valuation.press("Tab")
            await async_page.wait_for_timeout(500)

            # Purchase
            purchase = async_page.get_by_label("Purchase").first
            purchase_value = str(random.randint(1, 100))
            await purchase.fill(purchase_value)
            target_values["Purchase"] = purchase_value
            await purchase.press("Tab")
            await async_page.wait_for_timeout(500)

            # Extended Warranty
            extended_warranty = async_page.get_by_label("Extended Warranty").first
            warranty_value = str(random.randint(1, 100))
            await extended_warranty.fill(warranty_value)
            target_values["Extended Warranty"] = warranty_value
            await extended_warranty.press("Tab")
            await async_page.wait_for_timeout(500)

            # 3M / Body Care
            body_care = async_page.get_by_label("3M / Body Care").first
            body_care_value = str(fake.random_number(digits=4))
            await body_care.fill(body_care_value)
            target_values["3M / Body Care"] = body_care_value
            await body_care.press("Tab")
            await async_page.wait_for_timeout(500)

            # In House
            in_house = async_page.get_by_label("In House").first
            in_house_value = str(random.randint(1, 100))
            await in_house.fill(in_house_value)
            target_values["In House"] = in_house_value
            await in_house.press("Tab")
            await async_page.wait_for_timeout(500)

            # Accessories
            accessories = async_page.get_by_label("Accessories").first
            accessories_value = str(fake.random_number(digits=4))
            await accessories.fill(accessories_value)
            target_values["Accessories"] = accessories_value
            await accessories.press("Tab")
            await async_page.wait_for_timeout(500)

            # Attach target values
            target_values_str = "\n".join([f"{k}: {v}" for k, v in target_values.items()])
            allure.attach(target_values_str, "Target Values", allure.attachment_type.TEXT)

        with allure.step("Submit the target master form"):
            # submit - use button role to avoid matching other elements containing "Add"
            submit = async_page.get_by_role("button", name="Update")
            await submit.wait_for(state="visible", timeout=5000)
            await submit.click()
            
            # Wait for form submission to complete
            await async_page.wait_for_load_state("networkidle")
            await async_page.wait_for_timeout(1000)
            logger.info("Target master updated successfully")
            allure.attach("Target master form submitted successfully", "Submission Status", allure.attachment_type.TEXT)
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
