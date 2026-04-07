"""
driver_factory.py
-----------------
Responsible for creating and configuring the WebDriver instance.
Supports Chrome, Firefox, and Edge via WebDriverManager.
"""

import os
from selenium import webdriver
from selenium.webdriver.chrome.service import Service as ChromeService
from selenium.webdriver.firefox.service import Service as FirefoxService
from selenium.webdriver.edge.service import Service as EdgeService
from webdriver_manager.chrome import ChromeDriverManager
from webdriver_manager.firefox import GeckoDriverManager
from webdriver_manager.microsoft import EdgeChromiumDriverManager

from config.config import (
    BROWSER, HEADLESS, IMPLICIT_WAIT, PAGE_LOAD_TIMEOUT
)


class DriverFactory:
    """
    Factory class that abstracts WebDriver creation.
    Centralises browser configuration so tests remain browser-agnostic.
    """

    @staticmethod
    def get_driver() -> webdriver.Remote:
        """
        Instantiate and return a configured WebDriver.

        Returns:
            webdriver.Remote: A ready-to-use Selenium WebDriver instance.

        Raises:
            ValueError: If an unsupported browser name is provided.
        """
        browser = BROWSER.lower()

        if browser == "chrome":
            driver = DriverFactory._chrome_driver()
        elif browser == "firefox":
            driver = DriverFactory._firefox_driver()
        elif browser == "edge":
            driver = DriverFactory._edge_driver()
        else:
            raise ValueError(f"Unsupported browser: '{browser}'. Use 'chrome', 'firefox', or 'edge'.")

        driver.implicitly_wait(IMPLICIT_WAIT)
        driver.set_page_load_timeout(PAGE_LOAD_TIMEOUT)
        driver.maximize_window()
        return driver

    # ── Private helpers ──────────────────────────────────────────────────────

    @staticmethod
    def _chrome_driver() -> webdriver.Chrome:
        options = webdriver.ChromeOptions()
        if HEADLESS:
            options.add_argument("--headless=new")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--disable-gpu")
        options.add_argument("--window-size=1920,1080")
        options.add_argument("--disable-extensions")
        options.add_argument("--disable-infobars")
        options.add_experimental_option("excludeSwitches", ["enable-logging"])
        service = ChromeService(ChromeDriverManager().install())
        return webdriver.Chrome(service=service, options=options)

    @staticmethod
    def _firefox_driver() -> webdriver.Firefox:
        options = webdriver.FirefoxOptions()
        if HEADLESS:
            options.add_argument("--headless")
        service = FirefoxService(GeckoDriverManager().install())
        return webdriver.Firefox(service=service, options=options)

    @staticmethod
    def _edge_driver() -> webdriver.Edge:
        options = webdriver.EdgeOptions()
        if HEADLESS:
            options.add_argument("--headless=new")
        service = EdgeService(EdgeChromiumDriverManager().install())
        return webdriver.Edge(service=service, options=options)
