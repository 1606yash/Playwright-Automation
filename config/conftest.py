"""
Pytest configuration file with shared fixtures.
This file is automatically loaded by pytest before any test files.
"""
import sys
from pathlib import Path
import random

# Add the project root directory to Python path FIRST
# This allows test files in subdirectories to import config
_project_root = Path(__file__).parent.parent
if str(_project_root) not in sys.path:
    sys.path.insert(0, str(_project_root))

# Now import config after path is set up
import pytest
import pytest_asyncio
from playwright.async_api import async_playwright, Page
from config.config import ADMIN_BASE_URL, ADMIN_USERNAME, ADMIN_PASSWORD
from openpyxl import load_workbook

IMAGE_ID_MAP = {
    "Front Image": "front_image",
    "Back Image": "back_image",
    "Side Image": "side_image",
    "Inside Image": "inside_image",
    "Attach Recording": "recording",
    "Attachment":"attachment"
}

@pytest_asyncio.fixture(scope="function")
async def async_page():
    """
    Async page fixture for each test.
    Creates a fresh browser and page for each test.
    This avoids event loop conflicts while keeping code simple.
    """
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        context = await browser.new_context()
        page = await context.new_page()
        yield page
        await context.close()
        await browser.close()

async def perform_login(page: Page):
    """
    Helper function to perform login on a page.
    Uses the positive login test case logic.
    Call this function with a page object to log in.
    """
    await page.goto(ADMIN_BASE_URL)
    await page.fill("#normal_login_email_id", ADMIN_USERNAME)
    await page.fill("#normal_login_password", ADMIN_PASSWORD)
    await page.click("button[type='submit']")
    
    await page.wait_for_load_state("networkidle")
    
    # Verify login was successful using the same assertion as positive test
    title = await page.title()
    assert "Toyota" in title, "Login failed - title does not contain 'Toyota'"

async def open_ant_dropdown(page, label):
    return page.get_by_role("combobox", name=label)

async def select_ant_option(page,label,index=0,nth_dropdown=0,retries=5,retry_delay=700,value=None):
    dropdown = page.get_by_role("combobox", name=label).nth(nth_dropdown)

    # Wait for dropdown to be visible and enabled before interacting
    try:
        await dropdown.wait_for(state="visible", timeout=10000)
    except:
        dropdown = page.locator(
            f".ant-select:has(.ant-select-selection-placeholder:text('{label}'))"
        ).nth(nth_dropdown)

        await dropdown.wait_for(state="visible", timeout=10000)

    await dropdown.scroll_into_view_if_needed()
    await page.wait_for_timeout(300)

    for attempt in range(retries):
        await dropdown.click(force=True)
        # Wait a bit for dropdown to open and options to load
        await page.wait_for_timeout(1000)

        if value is not None:
            options = page.locator(f".ant-select-dropdown:visible .ant-select-item:has-text('{value}')")
        else:
            options = page.locator(".ant-select-dropdown:visible .ant-select-item")

        try:
            await options.first.wait_for(state="visible", timeout=15000)
            count = await options.count()

            if count > 0:
                selected_option = options.nth(min(index, count - 1))
                await selected_option.scroll_into_view_if_needed()
                await page.wait_for_timeout(300)  # Wait for scroll to complete
                
                # Wait for option to be in a stable state
                await selected_option.wait_for(state="visible", timeout=5000)
                
                # Try multiple click strategies
                try:
                    # First try clicking the option content div (more reliable)
                    content_div = selected_option.locator(".ant-select-item-option-content")
                    if await content_div.count() > 0:
                        await content_div.click(force=True, timeout=5000)
                    else:
                        # Fallback to clicking the option itself
                        await selected_option.click(force=True, timeout=5000)
                except:
                    # If content div click fails, try clicking the option directly
                    await selected_option.click(force=True, timeout=5000)
                
                # Wait for selection to register and dropdown to close
                await page.wait_for_timeout(500)
                
                # Verify dropdown closed (indicates selection was successful)
                try:
                    dropdown_menu = page.locator(".ant-select-dropdown:visible")
                    await dropdown_menu.wait_for(state="hidden", timeout=2000)
                except:
                    # If dropdown doesn't close, try pressing Escape
                    await page.keyboard.press("Escape")
                    await page.wait_for_timeout(300)
                
                return
        except Exception as e:
            # Close dropdown before retry
            await page.keyboard.press("Escape")
            await page.wait_for_timeout(retry_delay)
            if attempt == retries - 1:
                raise Exception(f"Failed to select option for {label} after {retries} retries: {str(e)}")

    raise Exception(f"No options found for {label} after {retries} retries")

async def upload_file(page: Page, label: str, file_path: str, timeout: int = 20000):
    image_id = IMAGE_ID_MAP.get(label)
    file_input = None

    # 1️⃣ If ID is mapped
    if image_id:
        # First try: ID itself is input
        file_input = page.locator(f"input#{image_id}")

        # If not found, try: ID is wrapper
        if not await file_input.count():
            file_input = page.locator(f"#{image_id} input[type='file']")

    # 2️⃣ Ant Design label → for attribute
    if not file_input or not await file_input.count():
        file_input = page.locator(
            f"xpath=//label[normalize-space()='{label}']/ancestor::div[contains(@class,'ant-form-item')]//input[@type='file']"
        )

    # 3️⃣ <p>Label</p> fallback
    if not await file_input.count():
        file_input = page.locator(
            f"xpath=//p[normalize-space()='{label}']/following-sibling::div//input[@type='file']"
        )

    # 🔍 Final safety check
    if not await file_input.count():
        raise Exception(f"Upload input not found for label: {label}")

    # ⏳ Wait only for attachment (hidden inputs are OK)
    await file_input.wait_for(state="attached", timeout=timeout)

    # 📎 Upload
    await file_input.set_input_files(file_path)

    await page.wait_for_timeout(500)



async def select_menu_item(page: Page, parent_menu: str, child_menu: str = None, timeout: int = 10000):
    """
    Common function to navigate to a menu item by selecting a parent menu and then a child menu,
    or just a single menu item if child_menu is not provided.
    
    Args:
        page: Playwright Page object
        parent_menu: Text of the parent menu/submenu to expand, or direct menu item to click
        child_menu: Optional text of the child menu item to click. If None, parent_menu is treated as a direct menu item
        timeout: Maximum time to wait for menu elements to appear (default: 10000ms)
    
    Example:
        await select_menu_item(async_page, "Masters", "Target")  # Parent-child menu
        await select_menu_item(async_page, "Dashboard")  # Direct menu item
        await select_menu_item(async_page, "Settings", "Preferences")  # Parent-child menu
    """
    if child_menu is None:
        # If child_menu is not provided, treat parent_menu as a direct menu item
        menu_link = page.get_by_role("link", name=parent_menu, exact=True)
        await menu_link.wait_for(state="visible", timeout=timeout)
        await menu_link.click()
        await page.wait_for_load_state("networkidle")
        await page.wait_for_timeout(1000)
    else:
        # First, find the parent submenu title and click it to expand the menu
        parent_submenu = page.locator(f".ant-menu-submenu-title:has-text('{parent_menu}')")
        await parent_submenu.wait_for(state="visible", timeout=timeout)
        await parent_submenu.click()
        await page.wait_for_timeout(500)
        
        # Now locate and click the child menu option inside the expanded parent submenu
        # Use exact match to avoid matching similar menu items
        child_menu_link = page.get_by_role("link", name=child_menu, exact=True)
        await child_menu_link.wait_for(state="visible", timeout=timeout)
        await child_menu_link.click()
        await page.wait_for_load_state("networkidle")
        await page.wait_for_timeout(1000)

async def select_date_picker(page: Page,label: str,select_today: bool = True,timeout: int = 5000):
    """
    Universal Ant Design date picker handler
    Supports:
    - Standard AntD <label> based forms
    - Custom layouts like Call Date (h6 based)
    """

    # 1️⃣ Standard AntD label-based date picker
    date_picker = page.locator(
        f".ant-form-item:has(label:has-text('{label}')) .ant-picker"
    )

    # 2️⃣ Fallback for Call Date–style layout
    if await date_picker.count() == 0:
        date_picker = page.locator(
           f"xpath=//h6[starts-with(normalize-space(),'{label}')]"
            f"/following-sibling::div"
            f"//div[contains(@class,'ant-picker')]"
        )

    await date_picker.first.wait_for(state="visible", timeout=timeout)
    await date_picker.first.scroll_into_view_if_needed()
    await date_picker.first.click()

    # Calendar popup
    calendar = page.locator(".ant-picker-dropdown:visible")
    await calendar.wait_for(state="visible", timeout=timeout)

    if select_today:
        await calendar.locator(
            ".ant-picker-cell-today .ant-picker-cell-inner"
        ).click()

    await page.wait_for_timeout(300)

async def select_year_picker(page: Page, label: str, year: int = None, timeout: int = 5000):
    """
    Common function to select a year from an Ant Design year picker.
    
    Args:
        page: Playwright Page object
        label: Label text of the form item (e.g., "Year")
        year: Year to select. If None, selects a random year within ±2 years of current year (default: None)
        timeout: Maximum time to wait for the year picker to appear (default: 5000ms)
    
    Example:
        await select_year_picker(async_page, "Year")
        await select_year_picker(async_page, "Year", year=2023)
    """
    
    # antd date picker for Year field (handle as antd Picker)
    year_picker = page.locator(
        f".ant-form-item:has(label:has-text('{label}')) .ant-picker"
    )
    await year_picker.wait_for(state="visible", timeout=timeout)
    await year_picker.scroll_into_view_if_needed()
    await year_picker.click()
    # Wait for dropdown/popup to appear
    calendar = page.locator(".ant-picker-dropdown:visible")
    await calendar.wait_for(state="visible", timeout=timeout)
    # Wait for calendar content to be loaded
    await calendar.locator(".ant-picker-content").wait_for(state="visible", timeout=timeout)
    # Wait for calendar animations to complete
    await page.wait_for_timeout(1000)

    # Determine which year to select
    if year is None:
        current_year = int(await page.evaluate("new Date().getFullYear()"))
        # Pick a year guaranteed to be visible in the panel (±2 years)
        year = random.randint(current_year - 2, current_year + 2)

    # Try clicking on the cell element (parent) instead of inner element to avoid interception
    year_cell = calendar.locator(
        f".ant-picker-cell:has(.ant-picker-cell-inner:text-is('{year}'))"
    )
    await year_cell.wait_for(state="visible", timeout=timeout)
    await year_cell.scroll_into_view_if_needed()
    # Wait for any animations to complete
    await page.wait_for_timeout(1000)
    
    # Try clicking the cell, then the inner element if that fails
    try:
        # Use force click to bypass interception issues with overlaying elements
        await year_cell.click(force=True, timeout=10000)
    except Exception:
        # If clicking the cell fails, try clicking the inner element
        inner_element = year_cell.locator(".ant-picker-cell-inner")
        await inner_element.click(force=True, timeout=10000)
    
    await page.wait_for_timeout(1000)
    
    # Verify the year was selected by checking if the picker dropdown is closed or value changed
    try:
        # Wait a bit for the selection to register
        await page.wait_for_timeout(1000)
        # Check if calendar is still open (it should close after selection)
        calendar_visible = await calendar.is_visible()
        if calendar_visible:
            # If calendar is still open, try pressing Enter or clicking outside
            await page.keyboard.press("Enter")
            await page.wait_for_timeout(300)
    except Exception:
        pass

async def select_time_picker(page: Page, label: str, timeout: int = 5000):
    time_input = page.locator(
        f"h6:has-text('{label}') >> xpath=following-sibling::div//input"
    )

    await time_input.wait_for(state="visible", timeout=timeout)
    
    # Wait for any existing time panels to close before opening a new one
    try:
        existing_panels = page.locator(".ant-picker-time-panel:visible")
        if await existing_panels.count() > 0:
            # Wait for closing animations to complete
            await page.wait_for_timeout(300)
            # Wait for all panels to be hidden
            await existing_panels.first.wait_for(state="hidden", timeout=2000)
    except:
        pass  # No existing panels, continue
    
    await time_input.click()
    await page.wait_for_timeout(300)  # Wait for animation to start

    # Wait for time panel - use .first to handle multiple panels during transition
    # Target the one that's visible and not in leave state
    panel = page.locator(".ant-picker-time-panel:visible:not(.ant-slide-up-leave)").first
    # If that doesn't work, fall back to just visible and use first
    try:
        await panel.wait_for(state="visible", timeout=timeout)
    except:
        # Fallback: wait for any visible panel and use first
        panel = page.locator(".ant-picker-time-panel:visible").first
        await panel.wait_for(state="visible", timeout=timeout)
    
    # Additional wait to ensure it's fully rendered
    await page.wait_for_timeout(200)

    # Select first available hour, minute, second
    await panel.locator(".ant-picker-time-panel-column").nth(0)\
        .locator(".ant-picker-time-panel-cell:not(.ant-picker-time-panel-cell-disabled)")\
        .first.click()

    await panel.locator(".ant-picker-time-panel-column").nth(1)\
        .locator(".ant-picker-time-panel-cell:not(.ant-picker-time-panel-cell-disabled)")\
        .first.click()

    # Close picker
    await page.keyboard.press("Enter")
    await page.wait_for_timeout(300)  # Wait for panel to close

async def download_file(page: Page, label: str, file_path: str, timeout: int = 20000):
    """
    Common function to download a file by clicking a button.
    
    Args:
        page: Playwright Page object
        label: Button label text (e.g., "Template")
        file_path: Full path where the downloaded file should be saved
        timeout: Maximum time to wait for the button to appear (default: 20000ms)
    
    Example:
        await download_file(async_page, "Template", "/path/to/template.xlsx")
    """
    # Wait for and click the download button, handling the download
    async with page.expect_download() as download_info:
        download_button = page.get_by_role("button", name=label)
        await download_button.wait_for(state="visible", timeout=timeout)
        await download_button.click()
    
    # Get the download object and save it
    download = await download_info.value
    await download.save_as(file_path)
    await page.wait_for_timeout(500)

def read_xlsx_headers(file_path: str):
    wb = load_workbook(file_path)
    sheet = wb.active

    headers = [cell.value for cell in sheet[1] if cell.value]
    return headers

def fill_template_with_fake_data(page: Page, template_path: str, fake_data: list):
    """
    Fill a single row (row 2) in the Excel template with fake data.
    
    Args:
        page: Playwright Page object (not used but kept for consistency)
        template_path: Path to the Excel template file
        fake_data: List of values to fill in the row (one value per column)
    """
    wb = load_workbook(template_path)
    sheet = wb.active

    # Fill only row 2 (first data row) with the fake_data
    # Each value in fake_data corresponds to a column
    for col_idx, value in enumerate(fake_data, start=1):
        cell = sheet.cell(row=2, column=col_idx)
        cell.value = value

    wb.save(template_path)