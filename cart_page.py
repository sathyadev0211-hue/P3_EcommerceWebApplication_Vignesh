"""
cart_page.py
------------
Page Object for the SauceDemo shopping cart page (/cart.html).
Verifies cart contents and provides navigation to checkout.
"""

from typing import Dict, List

from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webdriver import WebDriver

from pages.base_page import BasePage


class CartPage(BasePage):
    """Represents the cart review page (/cart.html)."""

    # ── Locators ─────────────────────────────────────────────────────────────
    _PAGE_TITLE       = (By.CLASS_NAME,  "title")
    _CART_ITEMS       = (By.CLASS_NAME,  "cart_item")
    _ITEM_NAME        = (By.CLASS_NAME,  "inventory_item_name")
    _ITEM_PRICE       = (By.CLASS_NAME,  "inventory_item_price")
    _ITEM_QTY         = (By.CLASS_NAME,  "cart_quantity")
    _CONTINUE_SHOP    = (By.ID,          "continue-shopping")
    _CHECKOUT_BUTTON  = (By.ID,          "checkout")

    def __init__(self, driver: WebDriver) -> None:
        super().__init__(driver)

    # ── Page Checks ──────────────────────────────────────────────────────────

    def is_on_cart_page(self) -> bool:
        """Return True when the cart URL is active."""
        return "cart.html" in self.get_current_url()

    def get_page_title(self) -> str:
        """Return the cart page heading."""
        return self.get_text(*self._PAGE_TITLE)

    # ── Cart Contents ─────────────────────────────────────────────────────────

    def get_cart_item_count(self) -> int:
        """Return number of line items in the cart."""
        return len(self.find_elements(*self._CART_ITEMS))

    def get_cart_item_names(self) -> List[str]:
        """Return all product names listed in the cart."""
        return [el.text.strip() for el in self.find_elements(*self._ITEM_NAME)]

    def get_cart_item_prices(self) -> List[str]:
        """Return all product prices listed in the cart."""
        return [el.text.strip() for el in self.find_elements(*self._ITEM_PRICE)]

    def get_cart_items(self) -> Dict[str, str]:
        """
        Return a dict mapping each cart product name to its price.
        """
        names  = self.get_cart_item_names()
        prices = self.get_cart_item_prices()
        return dict(zip(names, prices))

    def get_item_quantities(self) -> List[int]:
        """Return the quantity value for each cart line item."""
        qtys = self.find_elements(*self._ITEM_QTY)
        return [int(q.text.strip()) for q in qtys if q.text.strip().isdigit()]

    # ── Navigation ───────────────────────────────────────────────────────────

    def continue_shopping(self) -> None:
        """Click 'Continue Shopping' to return to the product page."""
        self.click(*self._CONTINUE_SHOP)

    def proceed_to_checkout(self) -> None:
        """Click the Checkout button to advance to step 1 of checkout."""
        self.click(*self._CHECKOUT_BUTTON)
