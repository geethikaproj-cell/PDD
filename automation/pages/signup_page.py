"""SignupScreen POM for AnemoScan."""
from appium.webdriver.common.appiumby import AppiumBy
from pages.base_page import BasePage


class SignupPage(BasePage):
    _name_field = (AppiumBy.ANDROID_UIAUTOMATOR,
                   'new UiSelector().className("android.widget.EditText").instance(0)')
    _email_field = (AppiumBy.ANDROID_UIAUTOMATOR,
                    'new UiSelector().className("android.widget.EditText").instance(1)')
    _password_field = (AppiumBy.ANDROID_UIAUTOMATOR,
                       'new UiSelector().className("android.widget.EditText").instance(2)')
    _signup_btn = (AppiumBy.ANDROID_UIAUTOMATOR,
                   'new UiSelector().text("Create account")')
    _back_btn = (AppiumBy.ACCESSIBILITY_ID, "Navigate up")
    _error_text = (AppiumBy.ANDROID_UIAUTOMATOR,
                   'new UiSelector().textContains("already")')

    def wait_for_screen(self, timeout: int = 15) -> bool:
        return self.is_present(self._signup_btn, timeout=timeout)

    def enter_name(self, name: str):
        self.fill(self._name_field, name)

    def enter_email(self, email: str):
        self.fill(self._email_field, email)

    def enter_password(self, password: str):
        self.fill(self._password_field, password)

    def tap_signup(self):
        self.tap(self._signup_btn)

    def signup(self, name: str, email: str, password: str):
        self.enter_name(name)
        self.enter_email(email)
        self.enter_password(password)
        self.hide_keyboard()
        self.tap_signup()

    def get_error(self) -> str:
        if self.is_present(self._error_text, timeout=5):
            return self.get_text(self._error_text)
        return ""

    def go_back(self):
        self.back()
