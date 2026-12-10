"""Appium WebDriver factory with retry logic."""
import time
import logging
from appium import webdriver
from appium.options import UiAutomator2Options

from config.appium_config import APPIUM_SERVER_URL, DESIRED_CAPS, IMPLICIT_WAIT

logger = logging.getLogger(__name__)


def create_driver(retries: int = 3, delay: float = 5.0):
    """Create and return an Appium UiAutomator2 driver with retry."""
    options = UiAutomator2Options().load_capabilities(DESIRED_CAPS)
    last_error = None
    for attempt in range(1, retries + 1):
        try:
            logger.info("Creating Appium driver (attempt %d/%d)…", attempt, retries)
            driver = webdriver.Remote(APPIUM_SERVER_URL, options=options)
            driver.implicitly_wait(IMPLICIT_WAIT)
            logger.info("Driver created successfully.")
            return driver
        except Exception as exc:
            last_error = exc
            logger.warning("Driver creation failed: %s — retrying in %.1fs", exc, delay)
            time.sleep(delay)
    raise RuntimeError(f"Could not create Appium driver after {retries} attempts: {last_error}")


def quit_driver(driver):
    """Safely quit the driver."""
    if driver:
        try:
            driver.quit()
        except Exception:
            pass
