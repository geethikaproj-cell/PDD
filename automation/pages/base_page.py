"""Base Page Object — shared utilities for all AnemoScan pages."""
import os
import time
import logging
from datetime import datetime

from appium.webdriver.common.appiumby import AppiumBy
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import (
    TimeoutException,
    NoSuchElementException,
    StaleElementReferenceException,
)

from config.appium_config import EXPLICIT_WAIT, SCREENSHOT_DIR

logger = logging.getLogger(__name__)
os.makedirs(SCREENSHOT_DIR, exist_ok=True)


class BasePage:
    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, EXPLICIT_WAIT)

    # ── Locator helpers ──────────────────────────────────────────
    def by_text(self, text):
        return (AppiumBy.ANDROID_UIAUTOMATOR,
                f'new UiSelector().text("{text}")')

    def by_text_contains(self, text):
        return (AppiumBy.ANDROID_UIAUTOMATOR,
                f'new UiSelector().textContains("{text}")')

    def by_desc(self, desc):
        return (AppiumBy.ACCESSIBILITY_ID, desc)

    def by_id(self, res_id):
        return (AppiumBy.ID, res_id)

    def by_class(self, cls):
        return (AppiumBy.CLASS_NAME, cls)

    # ── Wait helpers ─────────────────────────────────────────────
    def wait_for(self, locator, timeout=EXPLICIT_WAIT):
        return WebDriverWait(self.driver, timeout).until(
            EC.presence_of_element_located(locator)
        )

    def wait_visible(self, locator, timeout=EXPLICIT_WAIT):
        return WebDriverWait(self.driver, timeout).until(
            EC.visibility_of_element_located(locator)
        )

    def wait_clickable(self, locator, timeout=EXPLICIT_WAIT):
        return WebDriverWait(self.driver, timeout).until(
            EC.element_to_be_clickable(locator)
        )

    def is_present(self, locator, timeout=5) -> bool:
        try:
            WebDriverWait(self.driver, timeout).until(
                EC.presence_of_element_located(locator)
            )
            return True
        except (TimeoutException, NoSuchElementException):
            return False

    # ── Interaction helpers ──────────────────────────────────────
    def tap(self, locator, timeout=EXPLICIT_WAIT):
        el = self.wait_clickable(locator, timeout)
        el.click()
        return el

    def fill(self, locator, text: str, clear_first=True):
        el = self.wait_clickable(locator)
        if clear_first:
            el.clear()
        el.send_keys(text)
        return el

    def get_text(self, locator) -> str:
        return self.wait_visible(locator).text

    def scroll_to_text(self, text: str):
        self.driver.find_element(
            AppiumBy.ANDROID_UIAUTOMATOR,
            f'new UiScrollable(new UiSelector().scrollable(true)).scrollIntoView('
            f'new UiSelector().text("{text}"))',
        )

    def hide_keyboard(self):
        try:
            self.driver.hide_keyboard()
        except Exception:
            pass

    def back(self):
        self.driver.back()

    def screenshot(self, name: str = "") -> str:
        ts = datetime.utcnow().strftime("%Y%m%d_%H%M%S_%f")
        label = f"{name}_{ts}" if name else ts
        path = os.path.join(SCREENSHOT_DIR, f"{label}.png")
        self.driver.save_screenshot(path)
        logger.info("Screenshot saved: %s", path)
        return path

    def sleep(self, seconds: float):
        time.sleep(seconds)
