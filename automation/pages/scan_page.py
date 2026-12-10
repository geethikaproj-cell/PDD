"""ScanScreen POM for AnemoScan."""
from appium.webdriver.common.appiumby import AppiumBy
from pages.base_page import BasePage


class ScanPage(BasePage):
    _nail_chip = (AppiumBy.ANDROID_UIAUTOMATOR,
                  'new UiSelector().text("Nail Bed")')
    _conj_chip = (AppiumBy.ANDROID_UIAUTOMATOR,
                  'new UiSelector().text("Conjunctiva")')
    _choose_photo_btn = (AppiumBy.ANDROID_UIAUTOMATOR,
                         'new UiSelector().text("Choose photo")')
    _replace_photo_btn = (AppiumBy.ANDROID_UIAUTOMATOR,
                          'new UiSelector().text("Replace photo")')
    _remove_photo_btn = (AppiumBy.ANDROID_UIAUTOMATOR,
                         'new UiSelector().text("Remove photo")')
    _take_photo_btn = (AppiumBy.ANDROID_UIAUTOMATOR,
                       'new UiSelector().text("Take photo")')
    _continue_btn = (AppiumBy.ANDROID_UIAUTOMATOR,
                     'new UiSelector().text("Continue to patient details")')
    _error_text = (AppiumBy.ANDROID_UIAUTOMATOR,
                   'new UiSelector().textContains("photo")')
    _heading = (AppiumBy.ANDROID_UIAUTOMATOR,
                'new UiSelector().text("New scan")')

    def wait_for_screen(self, timeout: int = 15) -> bool:
        return self.is_present(self._heading, timeout=timeout)

    def select_nail_bed(self):
        self.tap(self._nail_chip)

    def select_conjunctiva(self):
        self.tap(self._conj_chip)

    def tap_choose_photo(self):
        self.tap(self._choose_photo_btn)

    def tap_remove_photo(self):
        if self.is_present(self._remove_photo_btn, timeout=5):
            self.tap(self._remove_photo_btn)

    def is_continue_enabled(self) -> bool:
        el = self.wait_for(self._continue_btn)
        return el.get_attribute("enabled") == "true"

    def tap_continue(self):
        self.tap(self._continue_btn)

    def get_error(self) -> str:
        if self.is_present(self._error_text, timeout=5):
            return self.get_text(self._error_text)
        return ""

    def nail_bed_has_photo(self) -> bool:
        # Chip shows checkmark icon when photo assigned
        loc = (AppiumBy.ANDROID_UIAUTOMATOR,
               'new UiSelector().descriptionContains("check")')
        return self.is_present(loc, timeout=3)
