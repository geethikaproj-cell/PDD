"""HistoryScreen POM for AnemoScan."""
from appium.webdriver.common.appiumby import AppiumBy
from pages.base_page import BasePage


class HistoryPage(BasePage):
    _heading = (AppiumBy.ANDROID_UIAUTOMATOR,
                'new UiSelector().text("Scan history")')
    _empty_state = (AppiumBy.ANDROID_UIAUTOMATOR,
                    'new UiSelector().textContains("No scans yet")')
    _scan_item = (AppiumBy.ANDROID_UIAUTOMATOR,
                  'new UiSelector().className("android.widget.FrameLayout").instance(1)')
    _refresh_btn = (AppiumBy.ANDROID_UIAUTOMATOR,
                    'new UiSelector().descriptionContains("Refresh")')
    _start_scan_btn = (AppiumBy.ANDROID_UIAUTOMATOR,
                       'new UiSelector().text("Start a scan")')

    def wait_for_screen(self, timeout: int = 15) -> bool:
        return self.is_present(self._heading, timeout=timeout)

    def is_empty(self) -> bool:
        return self.is_present(self._empty_state, timeout=5)

    def tap_refresh(self):
        if self.is_present(self._refresh_btn, timeout=5):
            self.tap(self._refresh_btn)

    def tap_first_scan(self):
        self.tap(self._scan_item)

    def get_scan_count(self) -> int:
        try:
            els = self.driver.find_elements(
                AppiumBy.ANDROID_UIAUTOMATOR,
                'new UiSelector().textContains("Nail Bed")',
            )
            return len(els)
        except Exception:
            return 0
