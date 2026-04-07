"""
checkout_page.py
----------------
Page Object for the SauceDemo multi-step checkout flow.
  Step 1 – /checkout-step-one.html  (customer info form)
  Step 2 – /checkout-step-two.html  (order summary)
  Complete – /checkout-complete.html (confirmation)
"""

from typing import Dict, List

from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webdriver import WebDriver

from pages.base_page import BasePage


class CheckoutPage(BasePage):
    """
    Covers all three checkout steps in a single page object,
    routing via URL-aware helper methods.
    """

    # ── Step 1 Locators ───────────────────────────────────────────────────────
    _FIRST_NAME   = (By.ID, "first-name")
    _LAST_NAME    = (By.ID, "last-name")
    _ZIP_CODE     = (By.ID, "postal-code")
    _CONTINUE_BTN = (By.ID, "continue")
    _CANCEL_BTN   = (By.ID, "cancel")
    _ERROR_MSG    = (By.CSS_SELECTOR, "[data-test='error']")

    # ── Step 2 Locators ───────────────────────────────────────────────────────
    _SUMMARY_ITEMS     = (By.CLASS_NAME, "cart_item")
    _SUMMARY_NAME      = (By.CLASS_NAME, "inventory_item_name")
    _SUMMARY_PRICE     = (By.CLASS_NAME, "inventory_item_price")
    _SUBTOTAL_LABEL    = (By.CLASS_NAME, "summary_subtotal_label")
    _TAX_LABEL         = (By.CLASS_NAME, "summary_tax_label")
    _TOTAL_LABEL       = (By.CLASS_NAME, "summary_total_label")
    _FINISH_BTN        = (By.ID,         "finish")
    _STEP2_CANCEL_BTN  = (By.ID,         "cancel")

    # ── Confirmation Locators ──────────────────────────────────────────────────
    _CONFIRM_HEADER    = (By.CLASS_NAME, "complete-header")
    _CONFIRM_TEXT      = (By.CLASS_NAME, "complete-text")
    _PONY_IMG          = (By.CLASS_NAME, "pony_express")
    _BACK_HOME_BTN     = (By.ID,         "back-to-products")

    def __init__(self, driver: WebDriver) -> None:
        super().__init__(driver)

    # ── Step 1 – Customer Info ─────────────────────────────────────────────────

    def is_on_step_one(self) -> bool:
        """Return True when the checkout step-one URL is active."""
        return "checkout-step-one" in self.get_current_url()

    def fill_customer_info(self, first: str, last: str, zip_code: str) -> None:
        """
        Fill in the customer information form fields.

        Args:
            first:    Customer's first name.
            last:     Customer's last name.
            zip_code: Postal/ZIP code.
        """
        self.type_text(*self._FIRST_NAME, first)
        self.type_text(*self._LAST_NAME,  last)
        self.type_text(*self._ZIP_CODE,   zip_code)

    def continue_to_step_two(self) -> None:
        """Submit the customer info form and proceed to the order summary."""
        self.click(*self._CONTINUE_BTN)

    def get_step_one_error(self) -> str:
        """Return the error message shown for invalid/missing form input."""
        if self.is_present(*self._ERROR_MSG):
            return self.get_text(*self._ERROR_MSG)
        return ""

    # ── Step 2 – Order Summary ────────────────────────────────────────────────

    def is_on_step_two(self) -> bool:
        """Return True when the checkout step-two URL is active."""
        return "checkout-step-two" in self.get_current_url()

    def get_summary_items(self) -> Dict[str, str]:
        """
        Return a dict of {product_name: price} from the order summary.
        """
        names  = [el.text.strip() for el in self.find_elements(*self._SUMMARY_NAME)]
        prices = [el.text.strip() for el in self.find_elements(*self._SUMMARY_PRICE)]
        return dict(zip(names, prices))

    def get_subtotal(self) -> str:
        """Return the item subtotal string (e.g. 'Item total: $39.98')."""
        return self.get_text(*self._SUBTOTAL_LABEL)

    def get_tax(self) -> str:
        """Return the tax string (e.g. 'Tax: $3.20')."""
        return self.get_text(*self._TAX_LABEL)

    def get_total(self) -> str:
        """Return the grand total string (e.g. 'Total: $43.18')."""
        return self.get_text(*self._TOTAL_LABEL)

    def finish_order(self) -> None:
        """Click Finish to place the order."""
        self.click(*self._FINISH_BTN)

    # ── Confirmation ──────────────────────────────────────────────────────────

    def is_on_confirmation(self) -> bool:
        """Return True when the checkout-complete URL is active."""
        return "checkout-complete" in self.get_current_url()

    def get_confirmation_header(self) -> str:
        """Return the big confirmation heading text."""
        return self.get_text(*self._CONFIRM_HEADER)

    def get_confirmation_text(self) -> str:
        """Return the confirmation body text."""
        return self.get_text(*self._CONFIRM_TEXT)

    def is_pony_image_visible(self) -> bool:
        """Return True if the order-success pony express image is shown."""
        return self.is_visible(*self._PONY_IMG)

    def back_to_products(self) -> None:
        """Click 'Back Home' to return to the product catalogue."""
        self.click(*self._BACK_HOME_BTN)
