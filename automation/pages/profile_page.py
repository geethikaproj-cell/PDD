"""ProfileScreen POM for AnemoScan."""
from appium.webdriver.common.appiumby import AppiumBy
from pages.base_page import BasePage


class ProfilePage(BasePage):
    _name_field = (AppiumBy.ANDROID_UIAUTOMATOR,
                   'new UiSelector().className("android.widget.EditText").instance(0)')
    _email_field = (AppiumBy.ANDROID_UIAUTOMATOR,
                    'new UiSelector().className("android.widget.EditText").instance(1)')
    _save_btn = (AppiumBy.ANDROID_UIAUTOMATOR,
                 'new UiSelector().text("Save")')
    _signout_btn = (AppiumBy.ANDROID_UIAUTOMATOR,
                    'new UiSelector().text("Sign out")')
    _success_snack = (AppiumBy.ANDROID_UIAUTOMATOR,
                      'new UiSelector().textContains("saved")')
    _profile_heading = (AppiumBy.ANDROID_UIAUTOMATOR,
                        'new UiSelector().text("Profile")')

    def wait_for_screen(self, timeout: int = 15) -> bool:
        return self.is_present(self._signout_btn, timeout=timeout)

    def get_name(self) -> str:
        return self.wait_for(self._name_field).get_attribute("text") or ""

    def get_email(self) -> str:
        return self.wait_for(self._email_field).get_attribute("text") or ""

    def update_name(self, name: str):
        self.fill(self._name_field, name)

    def update_email(self, email: str):
        self.fill(self._email_field, email)

    def save(self):
        self.hide_keyboard()
        self.tap(self._save_btn)

    def sign_out(self):
        self.tap(self._signout_btn)

    def is_save_visible(self) -> bool:
        return self.is_present(self._save_btn, timeout=5)

    def is_success_shown(self) -> bool:
        return self.is_present(self._success_snack, timeout=5)
