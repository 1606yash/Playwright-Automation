from playwright.async_api import Page
import pytest
from config.conftest import perform_login, open_ant_dropdown, select_ant_option, upload_file, select_date_picker, select_menu_item, select_time_picker
from config.config import fake, EXCHANGE_CAR_IMAGE_PATH, RECORDING_PATH
import random
from config.logger import logger
from modules.lead.utils.lead_helper import open_lead_by_contact, open_lead_tab, FESTIVALS
import allure

# Global contact number value to be used across multiple test functions
contact_no_value = str(fake.random_number(digits=10, fix_len=True))

@allure.epic("Lead Management")
@allure.feature("Add Lead without Exchange")
@allure.description("This test verifies the functionality of adding a new lead without exchange car, including customer information, vehicle details, and call log creation.")
@allure.severity(allure.severity_level.CRITICAL)
@pytest.mark.asyncio
async def test_add_lead_without_exchange(async_page: Page):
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
            await async_page.wait_for_timeout(2000)

        with allure.step("Fill Lead Type"):
            lead_type = await select_ant_option(async_page, "Lead Type")
            await async_page.wait_for_timeout(1000)

        with allure.step("Fill Customer Basic Information"):
            # Fill Contact Number (use first to avoid matching Alternate Contact Number)
            contact_no = async_page.get_by_label("Contact Number").first
            await contact_no.fill(contact_no_value)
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
            await alt_contact_no.fill(str(fake.random_number(digits=10, fix_len=True)))
            await alt_contact_no.press("Tab")

            address = async_page.get_by_label("Address")
            await address.fill(fake.address())
            await address.press("Tab")

        with allure.step("Fill Location Information"):
            state = await select_ant_option(async_page, "State", value="Chhattisgarh")
            await async_page.wait_for_load_state("networkidle")
            await async_page.wait_for_timeout(500)

            # Territory
            territory = await select_ant_option(async_page, "Territory")
            await async_page.wait_for_load_state("networkidle")
            await async_page.wait_for_timeout(1500)

            city = await select_ant_option(async_page, "City")
            await async_page.wait_for_timeout(1000)

            rto_location = await select_ant_option(async_page, "RTO Location")
            await async_page.wait_for_timeout(1000)
            
            area = await select_ant_option(async_page, "Area")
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

        with allure.step("Fill Banking Information"):
            bank = await select_ant_option(async_page, "Banker")
            await async_page.wait_for_timeout(1000)

        with allure.step("Fill New Vehicle Details"):
            # Fill Choice of Vehicle number
            choice_of_vehicle_number = async_page.get_by_label("Choice of Vehicle number").first
            vehicle_number = str(fake.random_number(digits=4, fix_len=True))
            await choice_of_vehicle_number.fill(vehicle_number)
            await choice_of_vehicle_number.press("Tab")

            # Expected Delivery Date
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
            await remark.fill(fake.text(max_nb_chars=200))
            await remark.press("Tab")

        with allure.step("Submit the lead form"):
            # submit - use button role to avoid matching other elements containing "Add"
            submit = async_page.get_by_role("button", name="Add")
            await submit.wait_for(state="visible", timeout=5000)
            await submit.click()
            
            # Wait for form submission to complete
            await async_page.wait_for_load_state("networkidle")
            await async_page.wait_for_timeout(3000)
            logger.info("Lead added successfully without exchange")

        with allure.step("Open lead by contact number"):
            await open_lead_by_contact(async_page, contact_no_value)
            await async_page.wait_for_load_state("networkidle")
            await async_page.wait_for_timeout(3000)
            logger.info("Lead opened successfully")

        with allure.step("Add call log to the lead"):
            await open_lead_tab(async_page, "Call Logs")
            await async_page.wait_for_load_state("networkidle")
            await async_page.wait_for_timeout(2000)
            await add_call_log(async_page)

        with allure.step("Add booking to the lead"):
            await open_lead_tab(async_page, "Bookings")
            await async_page.wait_for_load_state("networkidle")
            await async_page.wait_for_timeout(2000)
            await add_booking(async_page)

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

async def add_call_log(async_page: Page):
    try:
        logger.info("Adding call log")
        await async_page.wait_for_timeout(3000)

        # Call Date - use "Call Date:" with colon as shown in the HTML
        await select_date_picker(async_page, "Call Date:")
        await async_page.wait_for_timeout(3000)

        # Call Time - use "Call Time:" with colon to match HTML structure
        await select_time_picker(async_page, "Call Time:")
        await async_page.wait_for_timeout(3000)

        # Call Duration - use "Call Duration:" with colon to match HTML structure
        await select_time_picker(async_page, "Call Duration:")
        await async_page.wait_for_timeout(3000)

        # Next Follow Up Date
        await select_date_picker(async_page, "Next Follow Up Date:")
        await async_page.wait_for_timeout(3000)

        # Fill Notes (match HTML structure: textarea with id="notes" and placeholder="Notes")
        notes = async_page.locator("textarea#notes[placeholder='Notes']")
        await notes.wait_for(state="visible", timeout=5000)
        await notes.fill(fake.text(max_nb_chars=200))
        await notes.press("Tab")
        await async_page.wait_for_timeout(3000)

        # Attach Recording
        await upload_file(async_page, "Attach Recording", RECORDING_PATH)
        await async_page.wait_for_timeout(3000)
        
        # submit - use button role to avoid matching other elements containing "Add"
        submit = async_page.get_by_role("button", name="Save")
        await submit.wait_for(state="visible", timeout=5000)
        await submit.click()
        
        await async_page.wait_for_load_state("networkidle")
        await async_page.wait_for_timeout(3000)
        logger.info("Call log added successfully")
    except Exception as e:
        logger.error(f"Error: {e}")
        raise e

async def add_booking(async_page: Page):
    try:
        logger.info("Adding booking")
        await async_page.wait_for_timeout(3000)

        # Expected Date of Delivery
        await select_date_picker(async_page, "Expected Date of Delivery")
        await async_page.wait_for_timeout(3000)

        # Fill Choice of Vehicle number
        choice_of_vehicle_number = async_page.get_by_placeholder("Choice of Vehicle Number").first
        vehicle_number = str(fake.random_number(digits=4, fix_len=True))
        await choice_of_vehicle_number.fill(vehicle_number)
        await choice_of_vehicle_number.press("Tab")

        # fill Social Occasion (uses placeholder, not label)
        social_occasion = async_page.get_by_placeholder("Social Occasion").first
        await social_occasion.wait_for(state="visible", timeout=10000)
        await social_occasion.scroll_into_view_if_needed()
        await social_occasion.fill(random.choice(FESTIVALS))
        await social_occasion.press("Tab")
        await async_page.wait_for_timeout(500)

        # fill EX-Showroom
        ex_showroom = async_page.get_by_placeholder("Ex-Showroom Price")
        await ex_showroom.wait_for(state="visible", timeout=10000)
        await ex_showroom.fill(str(fake.random_number(digits=7, fix_len=True)))
        await ex_showroom.press("Tab")

        # select Insurance Type
        insurance_type = await select_ant_option(async_page, "Insurance Type")
        await async_page.wait_for_timeout(1000)
        
        # fill RTO Cost
        rto_cost = async_page.get_by_placeholder("RTO Cost")
        await rto_cost.wait_for(state="visible", timeout=10000)
        await rto_cost.fill(str(fake.random_number(digits=4, fix_len=True)))
        await rto_cost.press("Tab")

        # fill Cost of Registration
        cost_of_registration = async_page.get_by_placeholder("Cost of Registration")
        await cost_of_registration.fill(str(fake.random_number(digits=4, fix_len=True)))
        await cost_of_registration.press("Tab")
        
        # fill Extended Warranty
        extended_warranty = async_page.get_by_placeholder("Extended Warranty")
        await extended_warranty.fill(str(fake.random_number(digits=4, fix_len=True)))
        await extended_warranty.press("Tab")
        
        # fill AMC
        amc = async_page.get_by_placeholder("AMC")
        await amc.fill(str(fake.random_number(digits=4, fix_len=True)))
        await amc.press("Tab")
        
        # fill Tentative Accessories
        tentative_accessories = async_page.get_by_placeholder("Tentative Accessories")
        await tentative_accessories.fill(str(fake.random_number(digits=4, fix_len=True)))
        await tentative_accessories.press("Tab")

        # fill Fastag
        fastag = async_page.get_by_placeholder("Fastag")
        await fastag.fill(str(fake.random_number(digits=4, fix_len=True)))
        await fastag.press("Tab")

        # fill T-Gloss
        t_gloss = async_page.get_by_placeholder("T-Gloss")
        await t_gloss.fill(str(fake.random_number(digits=4, fix_len=True)))
        await t_gloss.press("Tab")

        # fill Other Logistcs Charges
        other_logistcs_charges = async_page.get_by_placeholder("Other Logistcs Charges")
        await other_logistcs_charges.fill(str(fake.random_number(digits=4, fix_len=True)))
        await other_logistcs_charges.press("Tab")

        road_tax_type = await select_ant_option(async_page, "Road Tax Type")
        await async_page.wait_for_timeout(1000)

        # fill Handling Charges
        handling_charges = async_page.get_by_placeholder("Handling Charges")
        await handling_charges.fill(str(fake.random_number(digits=4, fix_len=True)))
        await handling_charges.press("Tab")
        
        # fill Choice Number Charges
        choice_number_charges = async_page.get_by_placeholder("Choice Number Charges")
        await choice_number_charges.fill(str(fake.random_number(digits=4, fix_len=True)))
        await choice_number_charges.press("Tab")
        
        # fill Insurance Company
        insurance_company = async_page.get_by_placeholder("Insurance Company")
        await insurance_company.fill(fake.name())
        await insurance_company.press("Tab")
        
        # fill Discount Approval Insurance
        discount_approval_insurance = async_page.get_by_placeholder("Discount Approval Insurance")
        await discount_approval_insurance.fill(str(fake.random_number(digits=3, fix_len=True)))
        await discount_approval_insurance.press("Tab")

        # fill Consumer Offer
        consumer_offer = async_page.get_by_placeholder("Consumer Offer")
        await consumer_offer.fill(str(fake.random_number(digits=3, fix_len=True)))
        await consumer_offer.press("Tab")

        # fill Exchange Offer
        exchange_offer = async_page.get_by_placeholder("Exchange Offer")
        await exchange_offer.fill(str(fake.random_number(digits=3, fix_len=True)))
        await exchange_offer.press("Tab")

        # fill Corporate Offer
        corporate_offer = async_page.get_by_placeholder("Corporate Offer")
        await corporate_offer.fill(str(fake.random_number(digits=3, fix_len=True)))
        await corporate_offer.press("Tab")
        
        # fill Other OEM Offer
        other_oem_offer = async_page.get_by_placeholder("Other OEM Offer")
        await other_oem_offer.fill(str(fake.random_number(digits=3, fix_len=True)))
        await other_oem_offer.press("Tab")

        # fill Other Dealer Offer
        other_dealer_offer = async_page.get_by_placeholder("Other Dealer Offer")
        await other_dealer_offer.fill(str(fake.random_number(digits=3, fix_len=True)))
        await other_dealer_offer.press("Tab")

        # fill Additional Discount
        additional_discount = async_page.get_by_placeholder("Enter Additional Discount (₹0 - ₹10,00,000)")
        await additional_discount.fill(str(fake.random_number(digits=3, fix_len=True)))
        await additional_discount.press("Tab")

        # RC Copy
        await upload_file(async_page, "RC Copy", EXCHANGE_CAR_IMAGE_PATH)
        await async_page.wait_for_timeout(3000)

        # Old Car Insurance Copy
        await upload_file(async_page, "Old Car Insurance Copy", EXCHANGE_CAR_IMAGE_PATH)
        await async_page.wait_for_timeout(3000)

        # Old Car Foreclosure Statement
        await upload_file(async_page, "Old Car Foreclosure Statement", EXCHANGE_CAR_IMAGE_PATH)
        await async_page.wait_for_timeout(3000)

        # MR Copy
        await upload_file(async_page, "MR Copy", EXCHANGE_CAR_IMAGE_PATH)
        await async_page.wait_for_timeout(3000)

        # Order Booklet Copy
        await upload_file(async_page, "Order Booklet Copy", EXCHANGE_CAR_IMAGE_PATH)
        await async_page.wait_for_timeout(3000)

        with allure.step("Submit the booking form"):
            # submit - use button role to avoid matching other elements containing "Book"
            submit = async_page.get_by_role("button", name="Book")
            await submit.wait_for(state="visible", timeout=5000)
            await submit.click()
            await async_page.wait_for_timeout(2000)
            
        with allure.step("Handle Booking Successful modal"):
            # Wait for "Booking Successful!" modal to appear
            booking_modal = async_page.locator("text=Booking Successful!")
            await booking_modal.wait_for(state="visible", timeout=10000)
            
            # Click "Add Booking Amount" button
            await async_page.wait_for_load_state("networkidle")
            add_booking_amount_btn = async_page.get_by_role("button", name="Add Booking Amount")
            await add_booking_amount_btn.wait_for(state="visible", timeout=5000)
            await add_booking_amount_btn.click()
            await async_page.wait_for_timeout(2000)
            await add_payment(async_page)

    except Exception as e:
        logger.error(f"Error: {e}")
        raise e

async def add_payment(async_page: Page):
    try:
        logger.info("Adding payment")
        with allure.step("Fill Transaction form"):
            # Wait for Transaction modal to appear
            transaction_modal = async_page.locator("text=Transaction")
            await transaction_modal.wait_for(state="visible", timeout=10000)
            
            # Fill Amount
            amount_field = async_page.get_by_placeholder("Input Amount")
            await amount_field.wait_for(state="visible", timeout=5000)
            amount_value = str(fake.random_number(digits=6, fix_len=True))
            await amount_field.fill(amount_value)
            await amount_field.press("Tab")
            await async_page.wait_for_timeout(500)
            
            # Select Payment Mode
            payment_mode = await select_ant_option(async_page, "Payment Mode")
            await async_page.wait_for_timeout(1000)
            
            # Fill MR / UTR Number
            mr_utr_field = async_page.get_by_placeholder("Enter Number")
            await mr_utr_field.wait_for(state="visible", timeout=5000)
            await mr_utr_field.fill(str(fake.random_number(digits=12, fix_len=True)))
            await mr_utr_field.press("Tab")
            await async_page.wait_for_timeout(500)
            
            # Select Date of Payment
            await select_date_picker(async_page, "Date of Payment")
            await async_page.wait_for_timeout(1000)
            
            # Fill Remarks (optional)
            remarks_field = async_page.get_by_placeholder("Type the remarks if required")
            if await remarks_field.is_visible():
                await remarks_field.fill(fake.text(max_nb_chars=200))
                await remarks_field.press("Tab")
                await async_page.wait_for_timeout(500)

            with allure.step("Upload attachments"):
                await upload_file(async_page, "Attachment", EXCHANGE_CAR_IMAGE_PATH)
                await async_page.wait_for_timeout(1000)
            
            with allure.step("Submit the transaction form"):
                # submit - use button role to avoid matching other elements containing "Save"
                transaction_submit = async_page.get_by_role("button", name="Save")
                await transaction_submit.wait_for(state="visible", timeout=5000)
                await transaction_submit.click()
                await async_page.wait_for_timeout(2000)
            
            # Wait for form submission to complete
            await async_page.wait_for_load_state("networkidle")
            await async_page.wait_for_timeout(3000)
            logger.info("Transaction added successfully")
    except Exception as e:
        logger.error(f"Error: {e}")
        raise e
