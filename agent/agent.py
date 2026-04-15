"""
agent/agent.py — Main orchestrator.

Connects:
  parser.py  →  Gemini 2.5 Flash intent extraction
  actions.py →  Playwright browser automation

Entry point for the FastAPI WebSocket and CLI usage.
"""

import asyncio
import os
import sys
from playwright.async_api import async_playwright

from parser import parse_intent
from actions import (
    AgentError,
    login,
    create_user,
    reset_password,
    deactivate_user,
    delete_user,
    assign_license,
    check_user_exists,
    conditional_create_and_assign,
)

BASE_URL = "http://localhost:8000"

DIVIDER = "─" * 55


async def run_agent(user_input: str, log_callback=None) -> str:
    """
    Main entry point called by the WebSocket handler and CLI.

    Args:
        user_input:    Natural language IT support request.
        log_callback:  Optional callable(str) — used to stream logs to React over WebSocket.

    Returns:
        A human-readable result string.
    """

    def log(msg: str):
        print(msg)
        if log_callback:
            try:
                log_callback(msg)
            except Exception:
                pass  # Never crash the agent because of a callback error

    # Header
    log(DIVIDER)
    log(f"  AGENT RECEIVED: {user_input}")
    log(DIVIDER)
    log("")

    # Step 1: Parse intent
    log("Parsing intent with Gemini 2.5 Flash...")
    try:
        intent = await parse_intent(user_input)
    except Exception as e:
        err = f"Error: Gemini parsing failed: {e}"
        log(err)
        return err

    action = intent.get("action", "")
    params = intent.get("params", {})

    log(f"  → Action  : {action}")
    log(f"  → Params  : {params}")
    log("")

    if not action or action == "unknown_action":
        return "Error: Could not determine action from your request. Supported actions: create user, reset password, delete user, deactivate user, assign license."

    # Step 2: Launch browser
    headless = os.getenv("HEADLESS", "true").lower() == "true"
    log(f"Launching Chromium ({'headless' if headless else 'visible'} mode)...")
    result = "Error: Agent did not complete — unknown error."

    try:
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=headless, slow_mo=50)
            context = await browser.new_context(viewport={"width": 1280, "height": 800})
            page = await context.new_page()
            log("  → Browser launched in fresh context")

            # ── Step 3: Login ──
            log("")
            log("Logging in to admin panel...")
            await login(page, BASE_URL)
            log("  → Authenticated. Executing task...\n")

            # ── Step 4: Route to correct action ──
            log(f"Executing: {action}")
            log("")

            if action == "create_user":
                result = await create_user(page, BASE_URL, **params)

            elif action == "reset_password":
                result = await reset_password(page, BASE_URL, **params)

            elif action == "deactivate_user":
                result = await deactivate_user(page, BASE_URL, **params)

            elif action == "delete_user":
                result = await delete_user(page, BASE_URL, **params)

            elif action == "assign_license":
                result = await assign_license(page, BASE_URL, **params)

            elif action == "check_and_create_user":
                email = params.get("email", "")
                role  = params.get("role", "user")
                log(f"  → Checking if '{email}' exists...")
                exists = await check_user_exists(page, BASE_URL, email)
                if exists:
                    result = f"Skipped: User '{email}' already exists — no action taken."
                    log(f"  → {result}")
                else:
                    result = await create_user(page, BASE_URL, email, role)

            elif action == "conditional_create_and_assign":
                result = await conditional_create_and_assign(page, BASE_URL, **params)

            else:
                result = f"Error: Unknown action '{action}'. Supported: create_user, reset_password, deactivate_user, assign_license, check_and_create_user, conditional_create_and_assign"

            log("")
            log(DIVIDER)
            log(f"  RESULT: {result}")
            log(DIVIDER)

            # Brief pause so user can see final browser state
            await asyncio.sleep(2.5)
            await browser.close()

    except AgentError as e:
        # Expected, user-facing errors (user not found, already inactive, etc.)
        result = f"Error: {e}"
        log(f"\n  {result}")
    except Exception as e:
        # Unexpected technical errors
        result = f"Error: Unexpected error: {e}"
        log(f"\n  {result}")

    return result


# CLI entry point
if __name__ == "__main__":
    task = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else \
        "Create user john@company.com with admin role"

    if sys.platform == "win32":
        asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

    asyncio.run(run_agent(task))
