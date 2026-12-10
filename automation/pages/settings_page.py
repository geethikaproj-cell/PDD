"""SettingsScreen POM for AnemoScan."""
from appium.webdriver.common.appiumby import AppiumBy
from pages.base_page import BasePage


class SettingsPage(BasePage):
    _heading = (AppiumBy.ANDROID_UIAUTOMATOR,
                'new UiSelector().text("Settings")')
    _clear_history_btn = (AppiumBy.ANDROID_UIAUTOMATOR,
                          'new UiSelector().textContains("Clear")')
    _confirm_btn = (AppiumBy.ANDROID_UIAUTOMATOR,
                    'new UiSelector().text("Clear")')
    _cancel_btn = (AppiumBy.ANDROID_UIAUTOMATOR,
                   'new UiSelector().text("Cancel")')
    _back_btn = (AppiumBy.ACCESSIBILITY_ID, "Navigate up")

    def wait_for_screen(self, timeout: int = 15) -> bool:
        return self.is_present(self._heading, timeout=timeout)

    def tap_clear_history(self):
        self.tap(self._clear_history_btn)

    def confirm_clear(self):
        if self.is_present(self._confirm_btn, timeout=5):
            self.tap(self._confirm_btn)

    def cancel_clear(self):
        if self.is_present(self._cancel_btn, timeout=5):
            self.tap(self._cancel_btn)

    def go_back(self):
        self.back()
