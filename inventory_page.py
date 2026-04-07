"""
inventory_page.py
-----------------
Page Object for the SauceDemo product listing page (/inventory.html).
Manages product discovery, random selection, cart interactions,
sorting, and navigation.
"""

import random
from typing import Dict, List, Tuple

from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webdriver import WebDriver

from pages.base_page import BasePage


class InventoryPage(BasePage):
    """Represents the main product catalogue page after login."""

    # ── Locators ─────────────────────────────────────────────────────────────
    _PAGE_TITLE       = (By.CLASS_NAME, "title")
    _CART_ICON        = (By.CLASS_NAME, "shopping_cart_link")
    _CART_BADGE       = (By.CLASS_NAME, "shopping_cart_badge")
    _PRODUCT_ITEMS    = (By.CLASS_NAME, "inventory_item")
    _PRODUCT_NAME     = (By.CLASS_NAME, "inventory_item_name")
    _PRODUCT_PRICE    = (By.CLASS_NAME, "inventory_item_price")
    _ADD_TO_CART_BTN  = (By.CSS_SELECTOR, ".btn_primary.btn_inventory")
    _REMOVE_BTN       = (By.CSS_SELECTOR, ".btn_secondary.btn_inventory")
    _SORT_DROPDOWN    = (By.CLASS_NAME, "product_sort_container")
    _BURGER_MENU      = (By.ID,   "react-burger-menu-btn")
    _MENU_LOGOUT      = (By.ID,   "logout_sidebar_link")
    _MENU_RESET       = (By.ID,   "reset_sidebar_link")
    _MENU_CLOSE       = (By.ID,   "react-burger-cross-btn")
    _NAV_SIDEBAR      = (By.CLASS_NAME, "bm-menu-wrap")

    def __init__(self, driver: WebDriver) -> None:
        super().__init__(driver)

    # ── Page Checks ──────────────────────────────────────────────────────────

    def is_on_inventory_page(self) -> bool:
        """Return True when the inventory URL is loaded."""
        return "inventory.html" in self.get_current_url()

    def get_page_title(self) -> str:
        """Return the visible heading of the products page."""
        return self.get_text(*self._PAGE_TITLE)

    # ── Cart Icon ────────────────────────────────────────────────────────────

    def is_cart_icon_visible(self) -> bool:
        """Return True if the cart icon is displayed."""
        return self.is_visible(*self._CART_ICON)

    def get_cart_count(self) -> int:
        """Return the numeric badge count on the cart icon (0 if absent)."""
        if self.is_present(*self._CART_BADGE):
            badge_text = self.get_text(*self._CART_BADGE)
            return int(badge_text) if badge_text.isdigit() else 0
        return 0

    def go_to_cart(self) -> None:
        """Click the cart icon to navigate to the cart page."""
        self.click(*self._CART_ICON)

    # ── Products ──────────────────────────────────────────────────────────────

    def get_all_product_names(self) -> List[str]:
        """Return a list of every product name currently displayed."""
        elements = self.find_elements(*self._PRODUCT_NAME)
        return [el.text.strip() for el in elements]

    def get_all_product_prices(self) -> List[str]:
        """Return a list of every product price currently displayed (e.g. '$9.99')."""
        elements = self.find_elements(*self._PRODUCT_PRICE)
        return [el.text.strip() for el in elements]

    def get_all_products(self) -> Dict[str, str]:
        """
        Return an ordered dict of {product_name: price} for all displayed items.
        """
        names  = self.get_all_product_names()
        prices = self.get_all_product_prices()
        return dict(zip(names, prices))

    def select_random_products(self, count: int = 4) -> Dict[str, str]:
        """
        Randomly pick `count` products from the available listings.

        Args:
            count: How many products to select (default 4).

        Returns:
            Dict mapping selected product names to their prices.

        Raises:
            ValueError: If count exceeds available products.
        """
        all_products = self.get_all_products()
        if count > len(all_products):
            raise ValueError(
                f"Requested {count} products but only {len(all_products)} are available."
            )
        selected_names  = random.sample(list(all_products.keys()), count)
        return {name: all_products[name] for name in selected_names}

    def add_product_to_cart(self, product_name: str) -> None:
        """
        Click the 'Add to cart' button for a specific product by name.

        Args:
            product_name: Exact text of the product name as shown on the page.
        """
        items = self.find_elements(*self._PRODUCT_ITEMS)
        for item in items:
            name_el = item.find_element(By.CLASS_NAME, "inventory_item_name")
            if name_el.text.strip() == product_name:
                btn = item.find_element(By.CSS_SELECTOR, ".btn_inventory")
                btn.click()
                return
        raise LookupError(f"Product '{product_name}' not found on inventory page.")

    def add_products_to_cart(self, product_names: List[str]) -> None:
        """Add multiple products to the cart by name."""
        for name in product_names:
            self.add_product_to_cart(name)

    def is_product_in_cart(self, product_name: str) -> bool:
        """Return True if the product's button now reads 'Remove'."""
        items = self.find_elements(*self._PRODUCT_ITEMS)
        for item in items:
            name_el = item.find_element(By.CLASS_NAME, "inventory_item_name")
            if name_el.text.strip() == product_name:
                btn = item.find_element(By.CSS_SELECTOR, ".btn_inventory")
                return "remove" in btn.get_attribute("class").lower()
        return False

    # ── Sorting ──────────────────────────────────────────────────────────────

    def sort_products(self, option: str) -> None:
        """
        Change the sort dropdown to the given visible text option.

        Args:
            option: One of 'Name (A to Z)', 'Name (Z to A)',
                    'Price (low to high)', 'Price (high to low)'.
        """
        self.select_dropdown(*self._SORT_DROPDOWN, option)

    def get_active_sort_option(self) -> str:
        """Return the currently selected sort option text."""
        return self.get_dropdown_value(*self._SORT_DROPDOWN)

    # ── Sidebar Menu ──────────────────────────────────────────────────────────

    def open_menu(self) -> None:
        """Open the hamburger sidebar menu."""
        self.click(*self._BURGER_MENU)
        # wait for sidebar to slide open
        self.wait_for_text_in_element(By.ID, "react-burger-menu-btn", "")

    def logout(self) -> None:
        """Open the menu and click Logout."""
        self.open_menu()
        self.click(*self._MENU_LOGOUT)

    def reset_app_state(self) -> None:
        """Open the menu, click 'Reset App State', then close the menu."""
        self.open_menu()
        self.click(*self._MENU_RESET)
        self.click(*self._MENU_CLOSE)
