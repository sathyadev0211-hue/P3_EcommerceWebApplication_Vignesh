"""
test_saucedemo.py
-----------------
Full automated test suite for https://www.saucedemo.com/

Test Cases:
  TC-01  Login with various predefined users
  TC-02  Login with invalid credentials
  TC-03  Validate logout functionality
  TC-04  Check cart icon visibility
  TC-05  Random product selection and data extraction
  TC-06  Add selected products to cart and validate count
  TC-07  Validate product details inside the cart
  TC-08  Complete checkout and validate order confirmation
  TC-09  Validate sorting functionality
  TC-10  Validate Reset App State functionality

Follows OOP, Page Object Model, keyword-driven and data-driven patterns.
"""

import pytest

from config.config import (
    BASE_URL, USERS, LOCKED_OUT_USER, INVALID_CREDENTIALS,
    PRIMARY_USER, PRIMARY_PASSWORD, CHECKOUT_INFO,
)
from pages.login_page import LoginPage
from pages.inventory_page import InventoryPage
from pages.cart_page import CartPage
from pages.checkout_page import CheckoutPage
from utils.logger import get_logger

logger = get_logger("test_saucedemo")


# ═══════════════════════════════════════════════════════════════════════════════
# TC-01 – Login with various predefined users
# ═══════════════════════════════════════════════════════════════════════════════

class TestTC01LoginVariousUsers:
    """Verify that each predefined account behaves correctly at login."""

    @pytest.mark.parametrize("username, password", list(USERS.items()))
    def test_valid_users_can_login(self, driver, username, password):
        """
        Each entry in the USERS dict should land on the inventory page.
        """
        logger.info(f"[TC-01] Attempting login with user: '{username}'")
        driver.get(BASE_URL)
        login = LoginPage(driver)
        login.login(username, password)

        inventory = InventoryPage(driver)
        assert inventory.is_on_inventory_page(), (
            f"User '{username}' should reach inventory page, "
            f"but current URL is: {driver.current_url}"
        )
        assert inventory.get_page_title() == "Products", (
            f"Page title mismatch for user '{username}'."
        )
        logger.info(f"[TC-01] PASS – '{username}' logged in successfully.")

    @pytest.mark.parametrize("username, password", list(LOCKED_OUT_USER.items()))
    def test_locked_out_user_is_denied(self, driver, username, password):
        """
        The locked_out_user must not be allowed to log in and should see an error.
        """
        logger.info(f"[TC-01] Testing locked-out user: '{username}'")
        driver.get(BASE_URL)
        login = LoginPage(driver)
        login.login(username, password)

        assert login.is_error_displayed(), (
            f"Expected an error message for locked-out user '{username}'."
        )
        error_msg = login.get_error_message()
        assert "locked out" in error_msg.lower(), (
            f"Error message does not mention account lock. Got: '{error_msg}'"
        )
        logger.info(f"[TC-01] PASS – locked_out_user correctly blocked. Msg: '{error_msg}'")


# ═══════════════════════════════════════════════════════════════════════════════
# TC-02 – Login with invalid credentials
# ═══════════════════════════════════════════════════════════════════════════════

class TestTC02InvalidLogin:
    """Ensure that invalid credential combinations are rejected."""

    @pytest.mark.parametrize("username, password", INVALID_CREDENTIALS)
    def test_invalid_credentials_show_error(self, driver, username, password):
        """
        Every invalid combination must keep the user on the login page
        and display an appropriate error message.
        """
        logger.info(f"[TC-02] Testing invalid login: user='{username}', pass='{password}'")
        driver.get(BASE_URL)
        login = LoginPage(driver)
        login.login(username, password)

        assert login.is_error_displayed(), (
            f"Expected error for credentials ('{username}', '{password}') "
            f"but no error was shown."
        )
        assert login.is_on_login_page(), (
            "User should remain on the login page after failed login."
        )
        error = login.get_error_message()
        logger.info(f"[TC-02] PASS – Error shown: '{error}'")


# ═══════════════════════════════════════════════════════════════════════════════
# TC-03 – Validate logout functionality
# ═══════════════════════════════════════════════════════════════════════════════

class TestTC03Logout:
    """Confirm that the logout flow redirects back to the login screen."""

    def test_logout_redirects_to_login(self, logged_in_driver):
        """
        After login, clicking Logout via the burger menu must navigate
        the user back to the login page.
        """
        logger.info("[TC-03] Initiating logout...")
        inventory = InventoryPage(logged_in_driver)
        inventory.logout()

        login = LoginPage(logged_in_driver)
        assert login.is_on_login_page(), (
            f"After logout, expected login page but got: {logged_in_driver.current_url}"
        )
        # Also check the login button is present
        assert login.is_present(*LoginPage._LOGIN_BUTTON), (
            "Login button not found after logout."
        )
        logger.info("[TC-03] PASS – User redirected to login page.")


# ═══════════════════════════════════════════════════════════════════════════════
# TC-04 – Check cart icon visibility
# ═══════════════════════════════════════════════════════════════════════════════

class TestTC04CartIconVisibility:
    """Verify the shopping cart icon is accessible at all times post-login."""

    def test_cart_icon_is_visible(self, logged_in_driver):
        """
        The cart icon should be immediately visible after logging in.
        """
        logger.info("[TC-04] Checking cart icon visibility on inventory page...")
        inventory = InventoryPage(logged_in_driver)

        assert inventory.is_cart_icon_visible(), (
            "Cart icon is NOT visible on the inventory page after login."
        )
        logger.info("[TC-04] PASS – Cart icon is visible.")

    def test_cart_badge_absent_when_empty(self, logged_in_driver):
        """Cart badge should not appear when no items have been added."""
        inventory = InventoryPage(logged_in_driver)
        count = inventory.get_cart_count()
        assert count == 0, f"Expected empty cart (0), but badge shows {count}."
        logger.info("[TC-04] PASS – Cart badge correctly absent (empty cart).")


# ═══════════════════════════════════════════════════════════════════════════════
# TC-05 – Random product selection and data extraction
# ═══════════════════════════════════════════════════════════════════════════════

class TestTC05RandomProductSelection:
    """Verify random product selection retrieves accurate names and prices."""

    def test_select_four_random_products(self, logged_in_driver):
        """
        Select 4 of the 6 listed products randomly.
        Confirm that names and prices are non-empty strings.
        """
        logger.info("[TC-05] Performing random product selection (4 of 6)...")
        inventory = InventoryPage(logged_in_driver)

        all_products = inventory.get_all_products()
        logger.info(f"[TC-05] All available products: {all_products}")

        assert len(all_products) >= 4, (
            f"Expected at least 4 products on the page, found {len(all_products)}."
        )

        selected = inventory.select_random_products(4)
        logger.info(f"[TC-05] Randomly selected products: {selected}")

        assert len(selected) == 4, f"Expected 4 selected items, got {len(selected)}."

        for name, price in selected.items():
            assert name,  f"Product name is empty for entry: {name!r}"
            assert price, f"Product price is empty for '{name}'"
            assert price.startswith("$"), f"Price '{price}' does not start with '$'."

        logger.info("[TC-05] PASS – 4 products selected with valid names and prices.")


# ═══════════════════════════════════════════════════════════════════════════════
# TC-06 – Add selected products to cart and validate count
# ═══════════════════════════════════════════════════════════════════════════════

class TestTC06AddToCartValidation:
    """Add 4 randomly chosen products and confirm the cart badge reflects 4."""

    def test_cart_count_after_adding_four_products(self, logged_in_driver):
        """
        After adding 4 products, the cart icon badge should display '4'.
        """
        logger.info("[TC-06] Adding 4 random products to the cart...")
        inventory = InventoryPage(logged_in_driver)

        selected = inventory.select_random_products(4)
        logger.info(f"[TC-06] Products to add: {list(selected.keys())}")

        inventory.add_products_to_cart(list(selected.keys()))

        cart_count = inventory.get_cart_count()
        logger.info(f"[TC-06] Cart badge count after adding: {cart_count}")

        assert cart_count == 4, (
            f"Cart badge should show 4, but shows {cart_count}."
        )

        # Verify each product button switched to 'Remove'
        for name in selected:
            assert inventory.is_product_in_cart(name), (
                f"Product '{name}' button did not switch to 'Remove' state."
            )

        logger.info("[TC-06] PASS – Cart badge shows 4; all products in cart state.")


# ═══════════════════════════════════════════════════════════════════════════════
# TC-07 – Validate product details inside the cart
# ═══════════════════════════════════════════════════════════════════════════════

class TestTC07CartProductDetails:
    """Navigate to the cart and confirm items match what was added."""

    def test_cart_items_match_added_products(self, logged_in_driver):
        """
        Add 4 products, navigate to the cart, and assert the cart lists
        exactly those products with the correct prices.
        """
        logger.info("[TC-07] Validating cart item details...")
        inventory = InventoryPage(logged_in_driver)

        selected = inventory.select_random_products(4)
        inventory.add_products_to_cart(list(selected.keys()))

        inventory.go_to_cart()

        cart = CartPage(logged_in_driver)
        assert cart.is_on_cart_page(), "Expected to be on cart page."

        cart_items = cart.get_cart_items()
        logger.info(f"[TC-07] Items in cart: {cart_items}")

        assert cart.get_cart_item_count() == 4, (
            f"Cart should have 4 items but has {cart.get_cart_item_count()}."
        )

        for name, expected_price in selected.items():
            assert name in cart_items, (
                f"Product '{name}' not found in cart. Cart contains: {list(cart_items.keys())}"
            )
            assert cart_items[name] == expected_price, (
                f"Price mismatch for '{name}': expected {expected_price}, "
                f"got {cart_items[name]}."
            )

        # All quantities should be 1
        quantities = cart.get_item_quantities()
        assert all(q == 1 for q in quantities), (
            f"Expected all quantities to be 1, got: {quantities}"
        )

        logger.info("[TC-07] PASS – Cart items and prices match added products.")


# ═══════════════════════════════════════════════════════════════════════════════
# TC-08 – Complete checkout and validate order confirmation
# ═══════════════════════════════════════════════════════════════════════════════

class TestTC08Checkout:
    """Walk through the full checkout flow and verify confirmation message."""

    def test_complete_checkout_flow(self, logged_in_driver):
        """
        Full end-to-end flow:
          1. Add 4 products
          2. Navigate to cart
          3. Fill checkout form
          4. Screenshot the order summary
          5. Finish order
          6. Verify confirmation message
        """
        logger.info("[TC-08] Starting full checkout flow...")
        inventory = InventoryPage(logged_in_driver)

        # Step 1 – Add products
        selected = inventory.select_random_products(4)
        inventory.add_products_to_cart(list(selected.keys()))
        logger.info(f"[TC-08] Added products: {list(selected.keys())}")

        # Step 2 – Go to cart
        inventory.go_to_cart()
        cart = CartPage(logged_in_driver)
        assert cart.is_on_cart_page(), "Expected cart page."
        cart.proceed_to_checkout()

        # Step 3 – Fill customer info
        checkout = CheckoutPage(logged_in_driver)
        assert checkout.is_on_step_one(), "Expected checkout step 1."
        checkout.fill_customer_info(
            CHECKOUT_INFO["first_name"],
            CHECKOUT_INFO["last_name"],
            CHECKOUT_INFO["zip_code"],
        )
        checkout.continue_to_step_two()

        # Step 4 – Verify order summary and screenshot
        assert checkout.is_on_step_two(), "Expected checkout step 2 (order summary)."
        summary_items = checkout.get_summary_items()
        logger.info(f"[TC-08] Order summary: {summary_items}")

        for name in selected:
            assert name in summary_items, (
                f"Product '{name}' missing from order summary."
            )

        subtotal = checkout.get_subtotal()
        tax      = checkout.get_tax()
        total    = checkout.get_total()
        logger.info(f"[TC-08] Subtotal: {subtotal} | Tax: {tax} | Total: {total}")

        # Screenshot of order summary
        screenshot_path = checkout.take_screenshot("TC08_order_summary")
        logger.info(f"[TC-08] Order summary screenshot: {screenshot_path}")

        # Step 5 – Finish
        checkout.finish_order()

        # Step 6 – Confirmation
        assert checkout.is_on_confirmation(), "Expected checkout-complete page."
        header = checkout.get_confirmation_header()
        logger.info(f"[TC-08] Confirmation header: '{header}'")

        assert "thank you" in header.lower(), (
            f"Expected 'Thank you' in confirmation, got: '{header}'"
        )
        assert checkout.is_pony_image_visible(), (
            "Pony Express confirmation image not visible."
        )

        # Screenshot of confirmation
        confirm_ss = checkout.take_screenshot("TC08_order_confirmation")
        logger.info(f"[TC-08] Confirmation screenshot: {confirm_ss}")
        logger.info("[TC-08] PASS – Order completed and confirmation received.")


# ═══════════════════════════════════════════════════════════════════════════════
# TC-09 – Validate sorting functionality
# ═══════════════════════════════════════════════════════════════════════════════

class TestTC09Sorting:
    """Verify product list re-orders correctly for each sort option."""

    def _price_list(self, inventory: InventoryPage):
        """Extract prices as floats for comparison."""
        return [
            float(p.replace("$", "").strip())
            for p in inventory.get_all_product_prices()
        ]

    def test_sort_name_a_to_z(self, logged_in_driver):
        """Products should appear in ascending alphabetical order."""
        logger.info("[TC-09] Testing sort: Name (A to Z)")
        inventory = InventoryPage(logged_in_driver)
        inventory.sort_products("Name (A to Z)")
        names = inventory.get_all_product_names()
        assert names == sorted(names), f"A→Z sort failed. Got: {names}"
        logger.info("[TC-09] PASS – Name A to Z verified.")

    def test_sort_name_z_to_a(self, logged_in_driver):
        """Products should appear in descending alphabetical order."""
        logger.info("[TC-09] Testing sort: Name (Z to A)")
        inventory = InventoryPage(logged_in_driver)
        inventory.sort_products("Name (Z to A)")
        names = inventory.get_all_product_names()
        assert names == sorted(names, reverse=True), f"Z→A sort failed. Got: {names}"
        logger.info("[TC-09] PASS – Name Z to A verified.")

    def test_sort_price_low_to_high(self, logged_in_driver):
        """Products should appear in ascending price order."""
        logger.info("[TC-09] Testing sort: Price (low to high)")
        inventory = InventoryPage(logged_in_driver)
        inventory.sort_products("Price (low to high)")
        prices = self._price_list(inventory)
        assert prices == sorted(prices), f"Price low→high sort failed. Got: {prices}"
        logger.info("[TC-09] PASS – Price low to high verified.")

    def test_sort_price_high_to_low(self, logged_in_driver):
        """Products should appear in descending price order."""
        logger.info("[TC-09] Testing sort: Price (high to low)")
        inventory = InventoryPage(logged_in_driver)
        inventory.sort_products("Price (high to low)")
        prices = self._price_list(inventory)
        assert prices == sorted(prices, reverse=True), (
            f"Price high→low sort failed. Got: {prices}"
        )
        logger.info("[TC-09] PASS – Price high to low verified.")


# ═══════════════════════════════════════════════════════════════════════════════
# TC-10 – Validate Reset App State functionality
# ═══════════════════════════════════════════════════════════════════════════════

class TestTC10ResetAppState:
    """After adding items, Reset App State must clear cart and button states."""

    def test_reset_clears_cart(self, logged_in_driver):
        """
        Add products, trigger Reset App State via the menu,
        and confirm the cart badge disappears and buttons revert to 'Add to cart'.
        """
        logger.info("[TC-10] Testing Reset App State...")
        inventory = InventoryPage(logged_in_driver)

        # Add products to establish a non-empty cart
        selected = inventory.select_random_products(4)
        inventory.add_products_to_cart(list(selected.keys()))

        pre_count = inventory.get_cart_count()
        logger.info(f"[TC-10] Cart count before reset: {pre_count}")
        assert pre_count == 4, f"Expected 4 items in cart before reset, got {pre_count}."

        # Trigger reset
        inventory.reset_app_state()

        # Cart badge should be gone (count = 0)
        post_count = inventory.get_cart_count()
        logger.info(f"[TC-10] Cart count after reset: {post_count}")
        assert post_count == 0, (
            f"Expected 0 items in cart after reset, but badge shows {post_count}."
        )

        # All product buttons should revert to 'Add to cart' state
        for name in selected:
            in_cart = inventory.is_product_in_cart(name)
            assert not in_cart, (
                f"Product '{name}' still shows 'Remove' after Reset App State."
            )

        logger.info("[TC-10] PASS – Reset App State cleared cart and button states.")
