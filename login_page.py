"""
login_page.py
-------------
Page Object for the SauceDemo login screen.
Handles all login-related interactions and assertions.
"""

from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webdriver import WebDriver

from pages.base_page import BasePage


class LoginPage(BasePage):
    """Represents the SauceDemo login page (https://www.saucedemo.com/)."""

    # ── Locators ─────────────────────────────────────────────────────────────
    _USERNAME_INPUT  = (By.ID,   "user-name")
    _PASSWORD_INPUT  = (By.ID,   "password")
    _LOGIN_BUTTON    = (By.ID,   "login-button")
    _ERROR_MESSAGE   = (By.CSS_SELECTOR, "[data-test='error']")
    _ERROR_ICON      = (By.CSS_SELECTOR, ".error_icon")

    def __init__(self, driver: WebDriver) -> None:
        super().__init__(driver)

    # ── Actions ──────────────────────────────────────────────────────────────

    def enter_username(self, username: str) -> "LoginPage":
        """Type into the username field."""
        self.type_text(*self._USERNAME_INPUT, username)
        return self

    def enter_password(self, password: str) -> "LoginPage":
        """Type into the password field."""
        self.type_text(*self._PASSWORD_INPUT, password)
        return self

    def click_login(self) -> None:
        """Click the Login button."""
        self.click(*self._LOGIN_BUTTON)

    def login(self, username: str, password: str) -> None:
        """
        Convenience method – fills in credentials and submits the form.

        Args:
            username: The SauceDemo username.
            password: The corresponding password.
        """
        self.enter_username(username)
        self.enter_password(password)
        self.click_login()

    # ── Assertions ───────────────────────────────────────────────────────────

    def get_error_message(self) -> str:
        """Return the visible error message text (empty string if absent)."""
        if self.is_present(*self._ERROR_MESSAGE):
            return self.get_text(*self._ERROR_MESSAGE)
        return ""

    def is_error_displayed(self) -> bool:
        """Return True if the login error banner is visible."""
        return self.is_visible(*self._ERROR_MESSAGE)

    def is_on_login_page(self) -> bool:
        """Return True if the current URL is the login page."""
        return "saucedemo.com" in self.get_current_url() and "inventory" not in self.get_current_url()
