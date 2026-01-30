import pytest
import os
from playwright.async_api import Page
from config.conftest import perform_login, download_file, read_xlsx_headers, fill_template_with_fake_data
from config.config import PUBLIC_DIR,fake
from config.logger import logger 
import random
import string
from datetime import datetime
from openpyxl import load_workbook
import allure

async def download_template_file(page: Page, template_name: str = "new_vehicle_stock_template.xlsx") -> str:
    """
    Downloads a template file from the current page.
    
    Args:
        page: Playwright Page object
        template_name: Name of the template file to download (default: "new_vehicle_stock_template.xlsx")
    
    Returns:
        str: Full path to the downloaded template file
    
    Example:
        template_path = await download_template_file(async_page, "new_vehicle_stock_template.xlsx")
    """
    # Generate template path
    template_path = os.path.join(str(PUBLIC_DIR), template_name)
    os.makedirs(str(PUBLIC_DIR), exist_ok=True)

    # Download template (download_file handles the expect_download internally)
    await download_file(page, "Template", template_path)
    
    return template_path

def get_existing_chassis_numbers(template_path: str, headers: list) -> set:
    """
    Get all existing chassis numbers from the Excel template file.
    
    Args:
        template_path: Path to the Excel template file
        headers: List of header names
    
    Returns:
        set: Set of existing chassis numbers
    """
    wb = load_workbook(template_path)
    sheet = wb.active
    
    # Find the chassis number column index
    chassis_col_idx = None
    for idx, header in enumerate(headers, start=1):
        if header and header.lower().strip() == "chassis no":
            chassis_col_idx = idx
            break
    
    existing_chassis_numbers = set()
    if chassis_col_idx:
        for row in sheet.iter_rows(min_row=2, values_only=False):
            chassis_cell = row[chassis_col_idx - 1]  # Convert to 0-based index
            if chassis_cell.value:
                existing_chassis_numbers.add(str(chassis_cell.value).strip())
    
    return existing_chassis_numbers

def generate_unique_chassis_number(existing_chassis_numbers: set) -> str:
    """
    Generate a unique chassis number that doesn't exist in the provided set.
    
    Args:
        existing_chassis_numbers: Set of existing chassis numbers to avoid
    
    Returns:
        str: A unique 17-character alphanumeric chassis number
    """
    max_attempts = 100
    for attempt in range(max_attempts):
        # Generate a new 17-character alphanumeric chassis number
        new_chassis = ''.join(random.choices(string.ascii_uppercase + string.digits, k=17))
        if new_chassis not in existing_chassis_numbers:
            return new_chassis
    
    raise ValueError(f"Could not generate unique chassis number after {max_attempts} attempts")

def generate_fake_xlsx_value(header: str, unique_chassis: str = None):
    h = header.lower().strip()
    if h == "chassis no":
        # Use the provided unique chassis number or generate a random one
        if unique_chassis:
            return unique_chassis
        # Generate a random alphanumeric 17-character string for chassis no
        return ''.join(random.choices(string.ascii_uppercase + string.digits, k=17))
    elif h == "stock status":
        return random.choice(["Physical", "Transit", "MDDP"])
    elif h == "model":
        return random.choice(["Innova Crysta"])
    elif h == "variant":
        return random.choice(["GX LE MT (IMVIK)", "GX-MT FLT (IMVI4)", "VX-MT (IMVIC)"])
    elif h == "color":
        return random.choice(["Super White"])
    elif h == "fuel":
        return random.choice(["Diesel"])
    elif h == "seater":
        return random.choice(["8"])
    elif h == "tkm price":
        return random.randint(100000, 1000000)
    elif h == "wddp date":
        return datetime.now().strftime("%Y-%m-%d")
    elif h == "oem invoice date":
        return datetime.now().strftime("%Y-%m-%d")
    elif h == "physical location":
        return random.choice(["Bilaspur", "Durg", "Ambikapur","Korba"])
    else:
        return None

@allure.epic("Stock Management")
@allure.feature("Bulk Upload Stock")
@allure.description("This test verifies the functionality of bulk uploading stock data by downloading a template, filling it with fake data, and uploading it back to the system.")
@allure.severity(allure.severity_level.CRITICAL)
@pytest.mark.asyncio
async def test_bulk_upload_stock(async_page: Page):
    """
    Test case for bulk upload stock functionality.
    Downloads the template file and verifies the download.
    """
    try:
        with allure.step("Login to the application"):
            await perform_login(async_page)
        await async_page.wait_for_load_state("networkidle")
        await async_page.wait_for_timeout(800)

        with allure.step("Navigate to Stock page"):
            stock_link = async_page.get_by_role("link", name="Stock")
            await stock_link.wait_for(state="visible", timeout=10000)
            await stock_link.click()
            await async_page.wait_for_timeout(800)

        with allure.step("Download template file"):
            template_path = await download_template_file(async_page)
            logger.info(f"Template downloaded successfully to: {template_path}")
            allure.attach(template_path, "Template Path", allure.attachment_type.TEXT)

        with allure.step("Read and verify template headers"):
            # Read headers from template
            headers = read_xlsx_headers(template_path)
            logger.info(f"Headers: {headers}")
            allure.attach("\n".join(headers), "Template Headers", allure.attachment_type.TEXT)

            # Verify headers
            assert headers == ["Chassis No", "Stock Status", "Model", "Variant", "Color", "Fuel", "Seater", "TKM Price", "WDDP Date", "OEM Invoice Date", "Physical Location"], "Headers do not match"

        with allure.step("Generate unique chassis number"):
            # Get existing chassis numbers from the template to ensure uniqueness
            existing_chassis_numbers = get_existing_chassis_numbers(template_path, headers)
            logger.info(f"Existing chassis numbers in template: {len(existing_chassis_numbers)}")
            
            # Generate a unique chassis number
            unique_chassis = generate_unique_chassis_number(existing_chassis_numbers)
            logger.info(f"Generated unique chassis number: {unique_chassis}")
            allure.attach(unique_chassis, "Unique Chassis Number", allure.attachment_type.TEXT)

        with allure.step("Fill template with fake data"):
            # Generate fake data for each header with unique chassis number
            fake_data = [generate_fake_xlsx_value(header, unique_chassis if header == "Chassis No" else None) for header in headers]
            logger.info(f"Fake data: {fake_data}")
            fake_data_str = "\n".join([f"{headers[i]}: {fake_data[i]}" for i in range(len(headers))])
            allure.attach(fake_data_str, "Fake Data", allure.attachment_type.TEXT)

            # Fill the template with fake data
            fill_template_with_fake_data(async_page, template_path, fake_data)
            await async_page.wait_for_timeout(2000)
            logger.info("Template filled with fake data")

        with allure.step("Open Bulk Update modal"):
            bulk_upload_link = async_page.get_by_role("button", name="Bulk Update")
            await bulk_upload_link.wait_for(state="visible", timeout=10000)
            await bulk_upload_link.click()
            await async_page.wait_for_timeout(800)

            # Wait for modal to appear
            modal = async_page.locator(".ant-modal-content:visible")
            await modal.wait_for(state="visible", timeout=10000)
            logger.info("Bulk Update modal opened")

        with allure.step("Upload filled template file"):
            # Upload file in the modal
            upload_area = modal.locator(".ant-upload-drag")
            await upload_area.wait_for(state="visible", timeout=5000)
            
            # Find the file input inside the upload area
            file_input = modal.locator("input[type='file'][accept*='.xlsx']")
            await file_input.set_input_files(template_path)
            logger.info(f"File uploaded to modal: {template_path}")
            allure.attach(template_path, "Uploaded File Path", allure.attachment_type.TEXT)
            
            # Wait for file to be processed and Update button to appear
            await async_page.wait_for_timeout(2000)
            
            # Wait for Update button to be visible
            update_button = modal.get_by_role("button", name="Update")
            await update_button.wait_for(state="visible", timeout=10000)
            await update_button.click()
            
            # Wait for form submission to complete
            await async_page.wait_for_load_state("networkidle")
            await async_page.wait_for_timeout(1000)
            logger.info("Stock updated successfully")
            allure.attach("Bulk upload completed successfully", "Upload Status", allure.attachment_type.TEXT)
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
