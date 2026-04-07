"""
base_page.py
------------
Abstract base class for all Page Objects.
Encapsulates common Selenium interactions so individual page classes
stay concise and focused on page-specific behaviour.
"""

import os
import time
from typing import List

from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By
from selenium.common.exceptions import (
    TimeoutException, NoSuchElementException, ElementNotInteractableException
)

from config.config import EXPLICIT_WAIT, SCREENSHOT_DIR


class BasePage:
    """
    Provides generic helper methods used across all page objects.
    All page-specific classes must inherit from this class.
    """

    def __init__(self, driver: WebDriver) -> None:
        self.driver = driver
        self.wait = WebDriverWait(driver, EXPLICIT_WAIT)
        os.makedirs(SCREENSHOT_DIR, exist_ok=True)

    # ── Navigation ───────────────────────────────────────────────────────────

    def open(self, url: str) -> None:
        """Navigate the browser to the specified URL."""
        self.driver.get(url)

    def get_current_url(self) -> str:
        """Return the current page URL."""
        return self.driver.current_url

    def get_title(self) -> str:
        """Return the current page title."""
        return self.driver.title

    # ── Element Finders ──────────────────────────────────────────────────────

    def find_element(self, by: By, locator: str) -> WebElement:
        """Wait for an element to be present and return it."""
        try:
            return self.wait.until(EC.presence_of_element_located((by, locator)))
        except TimeoutException:
            raise NoSuchElementException(
                f"Element not found after {EXPLICIT_WAIT}s: [{by}] '{locator}'"
            )

    def find_elements(self, by: By, locator: str) -> List[WebElement]:
        """Return all matching elements (may be empty list)."""
        return self.driver.find_elements(by, locator)

    def find_clickable(self, by: By, locator: str) -> WebElement:
        """Wait until an element is clickable and return it."""
        return self.wait.until(EC.element_to_be_clickable((by, locator)))

    def find_visible(self, by: By, locator: str) -> WebElement:
        """Wait until an element is visible and return it."""
        return self.wait.until(EC.visibility_of_element_located((by, locator)))

    # ── Interactions ─────────────────────────────────────────────────────────

    def click(self, by: By, locator: str) -> None:
        """Click an element after waiting for it to be clickable."""
        self.find_clickable(by, locator).click()

    def type_text(self, by: By, locator: str, text: str) -> None:
        """Clear a field and type the given text into it."""
        element = self.find_clickable(by, locator)
        element.clear()
        element.send_keys(text)

    def get_text(self, by: By, locator: str) -> str:
        """Return visible text of an element."""
        return self.find_visible(by, locator).text.strip()

    def is_visible(self, by: By, locator: str) -> bool:
        """Return True if the element is visible on the page."""
        try:
            self.wait.until(EC.visibility_of_element_located((by, locator)))
            return True
        except TimeoutException:
            return False

    def is_present(self, by: By, locator: str) -> bool:
        """Return True if the element is present in DOM (may not be visible)."""
        return len(self.driver.find_elements(by, locator)) > 0

    def select_dropdown(self, by: By, locator: str, visible_text: str) -> None:
        """Select an option from a <select> dropdown by its visible text."""
        element = self.find_element(by, locator)
        Select(element).select_by_visible_text(visible_text)

    def get_dropdown_value(self, by: By, locator: str) -> str:
        """Return the currently selected value of a <select> dropdown."""
        element = self.find_element(by, locator)
        return Select(element).first_selected_option.text.strip()

    # ── Screenshots ──────────────────────────────────────────────────────────

    def take_screenshot(self, name: str) -> str:
        """
        Capture a screenshot and save to the SCREENSHOT_DIR.

        Args:
            name: A descriptive filename (without extension).

        Returns:
            The full path to the saved screenshot.
        """
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        filename = f"{name}_{timestamp}.png"
        path = os.path.join(SCREENSHOT_DIR, filename)
        self.driver.save_screenshot(path)
        return path

    # ── Waits ────────────────────────────────────────────────────────────────

    def wait_for_url_to_contain(self, partial_url: str) -> bool:
        """Block until the current URL contains the expected substring."""
        try:
            self.wait.until(EC.url_contains(partial_url))
            return True
        except TimeoutException:
            return False

    def wait_for_text_in_element(self, by: By, locator: str, text: str) -> bool:
        """Block until an element's text includes the expected value."""
        try:
            self.wait.until(EC.text_to_be_present_in_element((by, locator), text))
            return True
        except TimeoutException:
            return False
