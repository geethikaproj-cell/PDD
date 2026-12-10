"""HomeScreen POM for AnemoScan."""
from appium.webdriver.common.appiumby import AppiumBy
from pages.base_page import BasePage


class HomePage(BasePage):
    _open_scanner_btn = (AppiumBy.ANDROID_UIAUTOMATOR,
                         'new UiSelector().text("Open scanner")')
    _scan_history_tile = (AppiumBy.ANDROID_UIAUTOMATOR,
                          'new UiSelector().text("Scan history")')
    _greeting = (AppiumBy.ANDROID_UIAUTOMATOR,
                 'new UiSelector().textContains("Hello,")')
    _settings_btn = (AppiumBy.ACCESSIBILITY_ID, "Settings")
    _nav_home = (AppiumBy.ANDROID_UIAUTOMATOR,
                 'new UiSelector().text("Home")')
    _nav_scan = (AppiumBy.ANDROID_UIAUTOMATOR,
                 'new UiSelector().text("Scan")')
    _nav_history = (AppiumBy.ANDROID_UIAUTOMATOR,
                    'new UiSelector().text("History")')
    _nav_profile = (AppiumBy.ANDROID_UIAUTOMATOR,
                    'new UiSelector().text("Profile")')

    def wait_for_screen(self, timeout: int = 20) -> bool:
        return self.is_present(self._open_scanner_btn, timeout=timeout)

    def is_on_screen(self) -> bool:
        return self.is_present(self._open_scanner_btn, timeout=5)

    def get_greeting(self) -> str:
        if self.is_present(self._greeting, timeout=5):
            return self.get_text(self._greeting)
        return ""

    def tap_open_scanner(self):
        self.tap(self._open_scanner_btn)

    def tap_scan_history(self):
        self.tap(self._scan_history_tile)

    def tap_settings(self):
        self.tap(self._settings_btn)

    def navigate_to(self, tab: str):
        """tab: 'Home' | 'Scan' | 'History' | 'Profile'"""
        mapping = {
            "Home": self._nav_home,
            "Scan": self._nav_scan,
            "History": self._nav_history,
            "Profile": self._nav_profile,
        }
        self.tap(mapping[tab])

    def get_scan_count(self) -> str:
        """Return the subtitle text of the scan history tile."""
        from appium.webdriver.common.appiumby import AppiumBy
        loc = (AppiumBy.ANDROID_UIAUTOMATOR,
               'new UiSelector().textContains("saved scan")')
        if self.is_present(loc, timeout=5):
            return self.get_text(loc)
        return ""
