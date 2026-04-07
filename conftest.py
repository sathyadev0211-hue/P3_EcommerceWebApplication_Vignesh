"""
conftest.py
-----------
Shared pytest fixtures used across all test modules.
The session-scoped driver fixture ensures the browser is opened once
and closed cleanly after all tests complete.

Individual test classes also expose a `logged_in` fixture that navigates
to the inventory page as the standard_user.
"""

import pytest

from config.config import BASE_URL, PRIMARY_USER, PRIMARY_PASSWORD
from pages.login_page import LoginPage
from pages.inventory_page import InventoryPage
from utils.driver_factory import DriverFactory
from utils.logger import get_logger

logger = get_logger("conftest")


# ── Driver fixture (function-scoped for test isolation) ───────────────────────

@pytest.fixture(scope="function")
def driver():
    """
    Provide a fresh WebDriver for each test function and ensure it is
    properly closed when the test finishes – even on failure.
    """
    logger.info("=== Creating WebDriver instance ===")
    _driver = DriverFactory.get_driver()
    yield _driver
    logger.info("=== Closing WebDriver instance ===")
    _driver.quit()


# ── Pre-logged-in driver ──────────────────────────────────────────────────────

@pytest.fixture(scope="function")
def logged_in_driver(driver):
    """
    Open the application and log in as standard_user.
    Yields the driver already on the inventory page.
    """
    driver.get(BASE_URL)
    login = LoginPage(driver)
    login.login(PRIMARY_USER, PRIMARY_PASSWORD)
    inventory = InventoryPage(driver)
    assert inventory.is_on_inventory_page(), "Login failed – not on inventory page."
    logger.info(f"Logged in as '{PRIMARY_USER}' successfully.")
    yield driver


# ── pytest-html report enrichment ─────────────────────────────────────────────

def pytest_configure(config):
    """Attach custom metadata to the HTML report header."""
    config._metadata = {
        "Project":     "SauceDemo Automated Testing",
        "Application": BASE_URL,
        "Browser":     "Chrome (Headless)",
        "Framework":   "Selenium + pytest",
        "Author":      "Automation Team",
    }


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Capture screenshot on test failure and embed it in the HTML report."""
    outcome = yield
    report  = outcome.get_result()

    if report.when == "call" and report.failed:
        driver_fixture = item.funcargs.get("driver") or item.funcargs.get("logged_in_driver")
        if driver_fixture:
            test_name = item.name.replace(" ", "_")
            try:
                path = driver_fixture.save_screenshot(f"screenshots/FAIL_{test_name}.png")
                logger.warning(f"Screenshot saved: screenshots/FAIL_{test_name}.png")
            except Exception as e:
                logger.error(f"Could not capture failure screenshot: {e}")
