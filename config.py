"""
config.py
---------
Central configuration for the SauceDemo automation framework.
All environment-specific constants and credentials are maintained here.
"""

# ── Application URL ──────────────────────────────────────────────────────────
BASE_URL = "https://www.saucedemo.com/"

# ── Valid Users ───────────────────────────────────────────────────────────────
USERS = {
    "standard_user":       "secret_sauce",
    "performance_glitch_user": "secret_sauce",
    "problem_user":        "secret_sauce",
    "error_user":          "secret_sauce",
    "visual_user":         "secret_sauce",
}

# Locked-out user is intentionally separate – expected to fail login
LOCKED_OUT_USER = {"locked_out_user": "secret_sauce"}

# ── Invalid Credentials (TC-02) ───────────────────────────────────────────────
INVALID_CREDENTIALS = [
    ("invalid_user",   "wrong_password"),
    ("",               "secret_sauce"),
    ("standard_user",  ""),
    ("random123",      "abc123"),
]

# ── Primary Test User ─────────────────────────────────────────────────────────
PRIMARY_USER     = "standard_user"
PRIMARY_PASSWORD = "secret_sauce"

# ── Checkout Details ──────────────────────────────────────────────────────────
CHECKOUT_INFO = {
    "first_name": "Test",
    "last_name":  "Automation",
    "zip_code":   "600001",
}

# ── Browser Configuration ─────────────────────────────────────────────────────
BROWSER           = "chrome"          # "chrome" | "firefox" | "edge"
HEADLESS          = True              # Set False to watch the browser
IMPLICIT_WAIT     = 10               # seconds
EXPLICIT_WAIT     = 15               # seconds
PAGE_LOAD_TIMEOUT = 30               # seconds

# ── Reporting ─────────────────────────────────────────────────────────────────
REPORT_DIR      = "reports"
SCREENSHOT_DIR  = "screenshots"
REPORT_TITLE    = "SauceDemo – Automation Test Report"


def config():
    return None