from playwright.async_api import Page

FESTIVALS = [
    "Diwali",
    "Holi",
    "Dussehra",
    "Navratri",
    "Ganesh Chaturthi",
    "Raksha Bandhan",
    "Eid",
    "Christmas",
    "New Year",
    "Pongal",
    "Onam",
    "Baisakhi",
    "Durga Puja",
    "Makar Sankranti",
]

async def open_lead_by_contact(page: Page, contact_number: str):
    search_input = page.get_by_role("textbox").first
    await search_input.wait_for(state="visible", timeout=5000)
    await search_input.fill(contact_number)
    await search_input.press("Enter")
    await page.wait_for_load_state("networkidle")
    await page.wait_for_timeout(1000)

    # Locate the row containing the contact number
    lead_row = page.locator("tbody tr", has_text=contact_number).first
    await lead_row.wait_for(state="visible", timeout=10000)

    # Click the Eye icon inside that row
    eye_button = lead_row.locator(
        "button:has(span[aria-label='eye'])"
    ).first

    await eye_button.wait_for(state="visible", timeout=5000)
    await eye_button.click()
    
    return lead_row


async def open_lead_tab(page: Page, tab_name: str):
    tab = page.get_by_role("tab", name=tab_name)
    await tab.wait_for(state="visible", timeout=10000)
    await tab.click()
    return tab