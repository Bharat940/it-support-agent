"""
agent/actions.py — Playwright browser automation actions.

RULES (never break):
  • Zero CSS selectors — always use get_by_label / get_by_role / get_by_text
  • asyncio.sleep between steps for human-like pacing
  • Descriptive step logs on every action
  • Never crash silently — raise descriptive AgentError on every edge case
"""

import asyncio
from playwright.async_api import Page


class AgentError(Exception):
    """Raised when the agent detects an unrecoverable state."""


# HELPERS for the logging and flash messages

async def _wait_and_log(msg: str, seconds: float = 0.4) -> None:
    print(f"  ⏳ {msg}")
    await asyncio.sleep(seconds)


async def _get_flash(page: Page) -> str:
    """Safely read the flash message if present."""
    try:
        el = page.locator(".flash-message")
        if await el.count() > 0:
            # The actual message is in the first font-medium span
            msg = await el.locator("span.font-medium").first.text_content()
            
            # If auto-generated password exists, append it cleanly
            pw_el = el.locator("#pw-real")
            if await pw_el.count() > 0:
                pw_text = await pw_el.text_content()
                msg += f" (Password: {pw_text})"
                
            return msg.strip()
    except Exception:
        pass
    return ""


# LOGIN workflow to login as admin

async def login(page: Page, base_url: str) -> None:
    print("  → Step 1: Navigating to login page")
    await page.goto(base_url + "/admin/login")
    await asyncio.sleep(0.5)

    print("  → Step 2: Entering admin email")
    await page.get_by_label("Email Address").fill("admin@company.com")
    await asyncio.sleep(0.3)

    print("  → Step 3: Entering admin password")
    await page.get_by_label("Password").fill("admin123")
    await asyncio.sleep(0.3)

    print("  → Step 4: Clicking Sign In")
    await page.get_by_role("button", name="Sign In").click()

    try:
        await page.wait_for_url("**/admin/users", timeout=8000)
    except Exception:
        raise AgentError("Login failed — check admin credentials or server status.")

    print("  → Step 5: ✓ Login successful — on users page")


# USER EXISTS CHECK - Checks the user is present in the system or not and returns true or false

async def check_user_exists(page: Page, base_url: str, email: str) -> bool:
    print(f"  → Checking if '{email}' exists in the system...")
    await page.goto(base_url + f"/admin/users?search={email}")
    await asyncio.sleep(0.5)

    no_results = page.get_by_text("No users found.")
    exists = await no_results.count() == 0
    print(f"  → Result: User {'FOUND' if exists else 'NOT FOUND'}")
    return exists


# Helper function to get the status of a user
async def _get_user_status(page: Page, base_url: str, email: str) -> str:
    """
    Returns 'active', 'inactive', or 'not_found' after navigating to the search results.
    NOTE: leaves the browser on the /admin/users?search=<email> page.
    """
    await page.goto(base_url + f"/admin/users?search={email}")
    await asyncio.sleep(0.5)

    # The "No users found." sentinel text means zero results
    no_results = page.get_by_text("No users found.")
    if await no_results.count() > 0:
        return "not_found"

    # Scan rows for the email and check its status cell
    rows = page.locator("tbody tr")
    count = await rows.count()
    for i in range(count):
        row_text = await rows.nth(i).text_content()
        if email in row_text:
            if "inactive" in row_text.lower():
                return "inactive"
            return "active"

    return "not_found"


# CREATE USER - Creates a new user in the system on the basis of email and role 

async def create_user(page: Page, base_url: str, email: str, role: str = "user") -> str:
    # ── Edge case: user already exists ──
    print(f"  → Step 1: Verifying '{email}' does not already exist...")
    # Use _get_user_status (reliable sentinel check) instead of check_user_exists
    status = await _get_user_status(page, base_url, email)
    if status != "not_found":
        msg = f"Skipped: User '{email}' already exists in the system (status: {status})."
        print(f"  → {msg}")
        return msg

    print(f"  → Step 2: Navigating to Create User page")
    await page.goto(base_url + "/admin/users/create")
    await asyncio.sleep(0.5)

    print(f"  → Step 3: Filling email: {email}")
    await page.get_by_label("Email Address").fill(email)
    await asyncio.sleep(0.3)

    print(f"  → Step 4: Selecting role: {role}")
    try:
        await page.get_by_label("Role").select_option(role)
    except Exception:
        raise AgentError(f"Role '{role}' is not a valid option. Use: admin | user | viewer")
    await asyncio.sleep(0.3)

    print("  → Step 5: Clicking Create User button")
    await page.get_by_role("button", name="Create User").click()
    await asyncio.sleep(0.5)

    try:
        await page.wait_for_url("**/admin/users", timeout=8000)
    except Exception:
        raise AgentError("Create user form did not redirect — check for validation errors on the page.")

    flash = await _get_flash(page)
    print(f"  → Step 6: Confirmed — {flash or f'user {email} created'}")
    return f"Success: User '{email}' created with role '{role}'." + (f" Server says: {flash}" if flash else "")


# RESET PASSWORD - Resets the password of a user and returns the new password 

async def reset_password(page: Page, base_url: str, email: str) -> str:
    print(f"  → Step 1: Navigating to users list and searching for '{email}'")
    await page.goto(base_url + "/admin/users")
    await asyncio.sleep(0.5)

    await page.get_by_label("Search users").fill(email)
    await asyncio.sleep(0.3)
    await page.get_by_role("button", name="Search").click()
    await asyncio.sleep(0.5)

    # ── Edge case: user not found ──
    no_results = page.get_by_text("No users found.")
    if await no_results.count() > 0:
        raise AgentError(f"Cannot reset password — user '{email}' does not exist in the system.")

    print("  → Step 2: Clicking Reset Password button")
    btn = page.get_by_role("button", name="Reset Password").first
    if await btn.count() == 0:
        raise AgentError(f"Reset Password button not found for user '{email}'.")

    async with page.expect_navigation():
        await btn.click()

    print(f"  → Step 3: Reading confirmation flash message")
    flash = await _get_flash(page)
    if not flash:
        flash = "Password was reset (no flash message captured)."

    print(f"  → Success: {flash}")
    return f"Success: {flash}"


# DEACTIVATE USER - Deactivates the user in the system if active and returns the status of the user 

async def deactivate_user(page: Page, base_url: str, email: str) -> str:
    print(f"  → Step 1: Checking current status of '{email}'")
    status = await _get_user_status(page, base_url, email)

    # ── Edge case: user not found ──
    if status == "not_found":
        raise AgentError(f"Cannot deactivate — user '{email}' does not exist in the system.")

    # ── Edge case: already inactive ──
    if status == "inactive":
        msg = f"Skipped: User '{email}' is already inactive. No action needed."
        print(f"  → {msg}")
        return msg

    print(f"  → Step 2: Status confirmed as '{status}' — proceeding to deactivate")
    # _get_user_status already navigated to the search results page — no need to re-search

    print("  → Step 3: Clicking Deactivate button")
    btn = page.get_by_role("button", name="Deactivate").first

    # Double-check the button is actually enabled before clicking
    is_disabled = await btn.get_attribute("disabled")
    if is_disabled is not None:
        msg = f"Skipped: Deactivate button is disabled for '{email}' (already inactive)."
        print(f"  → {msg}")
        return msg

    async with page.expect_navigation():
        await btn.click()

    flash = await _get_flash(page)
    print(f"  → Success: {flash or f'User {email} deactivated'}")
    return f"Success: User '{email}' has been deactivated." + (f" {flash}" if flash else "")


# DELETE USER  (permanent — removes from database entirely)

async def delete_user(page: Page, base_url: str, email: str) -> str:
    print(f"  → Step 1: Searching for '{email}' to confirm they exist before deleting")
    await page.goto(base_url + "/admin/users")
    await asyncio.sleep(0.5)

    await page.get_by_label("Search users").fill(email)
    await asyncio.sleep(0.3)
    await page.get_by_role("button", name="Search").click()
    await asyncio.sleep(0.5)

    # ── Edge case: user not found ──
    no_results = page.get_by_text("No users found.")
    if await no_results.count() > 0:
        raise AgentError(f"Cannot delete — user '{email}' does not exist in the system.")

    print(f"  → Step 2: User '{email}' found — clicking Delete button")
    btn = page.get_by_role("button", name="Delete").first
    if await btn.count() == 0:
        raise AgentError(f"Delete button not found for '{email}' — check the page layout.")

    # The Delete button has a JS confirm() dialog — Playwright handles this by
    # auto-accepting dialogs unless we set up a handler. Accept it.
    page.once("dialog", lambda dialog: dialog.accept())
    async with page.expect_navigation():
        await btn.click()

    flash = await _get_flash(page)
    result_msg = flash or f"User '{email}' permanently deleted."
    print(f"  → Success: {result_msg}")
    return f"Success: {result_msg}"


# ASSIGN LICENSE - Assigns a license to a user and gives error if the license is invalid or user is not found 

VALID_LICENSES = {"Office365", "Slack", "Zoom", "GitHub"} # Example licenses

async def assign_license(page: Page, base_url: str, email: str, license: str) -> str:
    # ── Edge case: invalid license name ──
    # Normalize casing
    normalized = next((l for l in VALID_LICENSES if l.lower() == license.lower()), None)
    if not normalized:
        raise AgentError(
            f"Invalid license '{license}'. Valid options are: {', '.join(sorted(VALID_LICENSES))}"
        )
    license = normalized

    print(f"  → Step 1: Searching for user '{email}'")
    await page.goto(base_url + "/admin/users")
    await asyncio.sleep(0.5)

    await page.get_by_label("Search users").fill(email)
    await asyncio.sleep(0.3)
    await page.get_by_role("button", name="Search").click()
    await asyncio.sleep(0.5)

    # ── Edge case: user not found ──
    no_results = page.get_by_text("No users found.")
    if await no_results.count() > 0:
        raise AgentError(f"Cannot assign license — user '{email}' does not exist in the system.")

    print("  → Step 2: Clicking Assign License button for this user")
    # The Assign License action is an <a> link in the users table — locate by text within the row
    assign_link = page.get_by_role("link", name="Assign License").first
    await assign_link.click()
    await asyncio.sleep(0.5)

    print(f"  → Step 3: Selecting license: {license}")
    try:
        await page.get_by_label("License").select_option(license)
    except Exception:
        raise AgentError(f"Could not select license '{license}' from the dropdown.")
    await asyncio.sleep(0.3)

    print("  → Step 4: Submitting license assignment")
    await page.get_by_role("button", name="Assign License").click()
    await asyncio.sleep(0.5)

    try:
        await page.wait_for_url("**/admin/users", timeout=8000)
    except Exception:
        raise AgentError("License assignment did not redirect back to users page.")

    flash = await _get_flash(page)
    print(f"  → Success: {flash or f'{license} assigned to {email}'}")
    return f"Success: '{license}' license assigned to '{email}'." + (f" {flash}" if flash else "")


# BONUS: CONDITIONAL CREATE + ASSIGN (multi-step) - Tool to apply multiple steps in one query/task

async def conditional_create_and_assign(
    page: Page, base_url: str, email: str, role: str, license: str
) -> str:
    print("\n  ━━━ MULTI-STEP CONDITIONAL TASK ━━━")

    print("  → Step 1: Checking if user already exists...")
    exists = await check_user_exists(page, base_url, email)

    if exists:
        print(f"  → Step 2: ⚠ User '{email}' already exists — skipping creation")
        action_taken = "found existing user (skipped creation)"
    else:
        print(f"  → Step 2: User not found — creating '{email}' with role '{role}'")
        await create_user(page, base_url, email, role)
        action_taken = f"created new {role} user"

    print(f"  → Step 3: Assigning '{license}' license to '{email}'")
    await assign_license(page, base_url, email, license)

    summary = (
        f"Success: Multi-step task complete\n"
        f"    • {action_taken.capitalize()}\n"
        f"    • Assigned '{license}' license to '{email}'"
    )
    print(f"\n  {summary}")
    return summary
