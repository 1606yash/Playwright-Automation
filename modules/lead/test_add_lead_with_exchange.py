from playwright.async_api import Page
import pytest
from config.conftest import perform_login, open_ant_dropdown, select_ant_option, upload_file, select_date_picker, select_year_picker,select_menu_item
from config.config import fake, EXCHANGE_CAR_IMAGE_PATH
import random
from config.logger import logger
import allure

@allure.epic("Lead Management")
@allure.feature("Add Lead with Exchange")
@allure.description("This test verifies the functionality of adding a new lead with exchange car details including customer information, vehicle details, exchange car specifications, and image uploads.")
@allure.severity(allure.severity_level.CRITICAL)
@pytest.mark.asyncio
async def test_add_lead_with_exchange(async_page: Page):
    try:
        with allure.step("Login to the application"):
            await perform_login(async_page)
        await async_page.wait_for_load_state("networkidle")
        await async_page.wait_for_timeout(800)

        with allure.step("Navigate to Leads page"):
            await select_menu_item(async_page, "Leads")

        with allure.step("Click Add new lead button"):
            add_new_lead = async_page.get_by_text("Add new lead")
            await add_new_lead.click()
            await async_page.wait_for_load_state("networkidle")
            await async_page.wait_for_timeout(2000)

        with allure.step("Fill Lead Type"):
            lead_type = await select_ant_option(async_page, "Lead Type")
            await async_page.wait_for_timeout(1000)

        with allure.step("Fill Customer Basic Information"):
            # Fill Contact Number (use first to avoid matching Alternate Contact Number)
            contact_no = async_page.get_by_label("Contact Number").first
            contact_number = str(fake.random_number(digits=10, fix_len=True))
            await contact_no.fill(contact_number)
            await contact_no.press("Tab")
            await async_page.wait_for_load_state("networkidle")

            customer_name = async_page.get_by_label("Name")
            name = fake.name()
            await customer_name.fill(name)
            await customer_name.press("Tab")

            email = async_page.get_by_label("Email")
            email_value = fake.email()
            await email.fill(email_value)
            await email.press("Tab")

            age = async_page.get_by_label("Age")
            # Age should be greater than 18
            age_value = str(random.randint(19, 80))
            await age.fill(age_value)
            await age.press("Tab")

            # Click Profession dropdown
            profession = await select_ant_option(async_page, "Profession")
            await async_page.wait_for_timeout(1000)

            alt_contact_no = async_page.get_by_label("Alternate Contact Number").first
            alt_contact = str(fake.random_number(digits=10, fix_len=True))
            await alt_contact_no.fill(alt_contact)
            await alt_contact_no.press("Tab")

            address = async_page.get_by_label("Address")
            address_value = fake.address()
            await address.fill(address_value)
            await address.press("Tab")

        with allure.step("Fill Location Information"):
            state = await select_ant_option(async_page, "State", value="Chhattisgarh")
            await async_page.wait_for_load_state("networkidle")
            await async_page.wait_for_timeout(500)

            territory = await select_ant_option(async_page, "Territory")
            await async_page.wait_for_load_state("networkidle")
            await async_page.wait_for_timeout(1500)

            city = await select_ant_option(async_page, "City")
            await async_page.wait_for_timeout(1000)

            rto_location = await select_ant_option(async_page, "RTO Location")
            await async_page.wait_for_timeout(1000)

            area = await select_ant_option(async_page, "Area",index=0)
            await async_page.wait_for_timeout(1000)

        with allure.step("Fill Customer Classification"):
            customer_type = await select_ant_option(async_page, "Customer Type")
            await async_page.wait_for_timeout(1000)

            enquiry_source = await select_ant_option(async_page, "Enquiry Source")
            await async_page.wait_for_timeout(1000)

            enquiry_sub_source_label = await open_ant_dropdown(async_page, "Enquiry Sub Source")
            if await enquiry_sub_source_label.is_visible():
                await enquiry_sub_source_label.click()
                enquiry_sub_source = await select_ant_option(async_page, "Enquiry Sub Source")
                await async_page.wait_for_timeout(1000)

        with allure.step("Enable Exchange Car option"):
            exchange_car = await select_ant_option(async_page, "Exchange Car",value="Yes")

        with allure.step("Fill Banking Information"):
            bank = await select_ant_option(async_page, "Banker")
            await async_page.wait_for_timeout(1000)

        with allure.step("Fill New Vehicle Details"):
            # Fill Choice of Vehicle number
            choice_of_vehicle_number = async_page.get_by_label("Choice of Vehicle number").first
            vehicle_number = str(fake.random_number(digits=4, fix_len=True))
            await choice_of_vehicle_number.fill(vehicle_number)
            await choice_of_vehicle_number.press("Tab")

            # Expected Delivery Date (Ant Design)
            await select_date_picker(async_page, "Expected Date of Delivery")

            # purchasing model
            await select_ant_option(async_page, "Model", index=0, nth_dropdown=0)
            await async_page.wait_for_timeout(1000)
            await select_ant_option(async_page, "Car Variant", index=0, nth_dropdown=0)
            await async_page.wait_for_timeout(1000)
            await select_ant_option(async_page, "Color", index=0, nth_dropdown=0)
            await async_page.wait_for_timeout(1000)
            await select_ant_option(async_page, "Fuel", index=0, nth_dropdown=0)
            await async_page.wait_for_timeout(1000)
            await select_ant_option(async_page, "Seater", index=0, nth_dropdown=0)
            await async_page.wait_for_timeout(1000)

            # Next Follow Up Date
            await select_date_picker(async_page, "Next Follow Up Date")

            # Fill remark (use first to avoid matching remark2)
            remark = async_page.get_by_label("Remark").first
            remark_text = fake.text(max_nb_chars=200)
            await remark.fill(remark_text)
            await remark.press("Tab")

        with allure.step("Fill Exchange Car Details"):
            # exchange make (first Make dropdown - should be unique)
            await select_ant_option(async_page, "Make")
            await async_page.wait_for_timeout(1000)
            await async_page.wait_for_load_state("networkidle")

            # exchange vehicle model (second Model dropdown - nth_dropdown=1)
            await select_ant_option(async_page, "Model",index=0,nth_dropdown=1)
            await async_page.wait_for_timeout(1000)
            await async_page.wait_for_load_state("networkidle")

            # exchange vehicle variant (first Car Variant dropdown)
            await select_ant_option(async_page, "Car Variant",index=0,nth_dropdown=1)
            await async_page.wait_for_timeout(1000)
            await async_page.wait_for_load_state("networkidle")

            # exchange transmission (first Transmission dropdown - should be unique in exchange section)
            await select_ant_option(async_page, "Transmission",index=0)
            await async_page.wait_for_timeout(1000)

            # exchange fuel type (second Fuel dropdown - nth_dropdown=1)
            await select_ant_option(async_page, "Fuel",index=0,nth_dropdown=1)
            await async_page.wait_for_timeout(1000)

            # year
            await select_year_picker(async_page, "Year")
            await async_page.wait_for_timeout(1000)

            # odometer
            odometer = async_page.get_by_label("Odometer")
            odometer_value = str(fake.random_number(digits=6, fix_len=True))
            await odometer.fill(odometer_value)
            await odometer.press("Tab")

            # expected price
            expected_price = async_page.get_by_label("Expected Price")
            price_value = str(fake.random_number(digits=6, fix_len=True))
            await expected_price.fill(price_value)
            await expected_price.press("Tab")

            # Insurance Validity
            await select_date_picker(async_page, "Insurance Validity")

            # remark2 (exchange car remark - use second match or field ID)
            remark2_selectors = ["#lead-form_remark2", "#add-lead-form_remark2", "#remark2", "textarea[name='remark2']"]
            remark2_filled = False
            for sel in remark2_selectors:
                if await async_page.locator(sel).count() > 0:
                    remark2 = async_page.locator(sel).first
                    remark2_text = fake.text(max_nb_chars=200)
                    await remark2.fill(remark2_text)
                    await remark2.press("Tab")
                    remark2_filled = True
                    break
            
            if not remark2_filled:
                # Fallback: use second match if field IDs don't work
                remark2 = async_page.get_by_label("Remark").nth(1)
                remark2_text = fake.text(max_nb_chars=200)
                await remark2.fill(remark2_text)
                await remark2.press("Tab")

        with allure.step("Upload Exchange Car Images"):
            # Wait for form to be ready after filling all exchange fields
            await async_page.wait_for_load_state("networkidle")
            await async_page.wait_for_timeout(1000)
            
            # Scroll down to ensure image upload fields are in view
            await async_page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
            await async_page.wait_for_timeout(1000)
            
            # Front Image - wait for the field to appear (may take time to render)
            await upload_file(async_page, "Front Image", EXCHANGE_CAR_IMAGE_PATH)
            
            # Back Image
            await upload_file(async_page, "Back Image", EXCHANGE_CAR_IMAGE_PATH)

            # Side Image
            await upload_file(async_page, "Side Image", EXCHANGE_CAR_IMAGE_PATH)

            # Inside Image
            await upload_file(async_page, "Inside Image", EXCHANGE_CAR_IMAGE_PATH)

        with allure.step("Submit the lead form"):
            # submit - use button role to avoid matching other elements containing "Add"
            submit = async_page.get_by_role("button", name="Add")
            await submit.wait_for(state="visible", timeout=5000)
            await submit.click()
            
            # Wait for form submission to complete
            await async_page.wait_for_load_state("networkidle")
            await async_page.wait_for_timeout(1000)
            logger.info("Lead added successfully with exchange")
            
    except Exception as e:
        logger.error(f"Error: {e}")
        # Attach screenshot on failure
        try:
            screenshot = await async_page.screenshot()
            allure.attach(screenshot, "Failure Screenshot", allure.attachment_type.PNG)
        except:
            pass
        # Attach page HTML on failure
        try:
            html = await async_page.content()
            allure.attach(html, "Page HTML", allure.attachment_type.HTML)
        except:
            pass
        raise e