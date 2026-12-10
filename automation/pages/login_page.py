"""LoginScreen POM for AnemoScan."""
from appium.webdriver.common.appiumby import AppiumBy
from pages.base_page import BasePage


class LoginPage(BasePage):
    # Locators derived from Flutter semantics / text
    _email_field = (AppiumBy.ANDROID_UIAUTOMATOR,
                    'new UiSelector().className("android.widget.EditText").instance(0)')
    _password_field = (AppiumBy.ANDROID_UIAUTOMATOR,
                       'new UiSelector().className("android.widget.EditText").instance(1)')
    _sign_in_btn = (AppiumBy.ANDROID_UIAUTOMATOR,
                    'new UiSelector().text("Sign in")')
    _create_account_btn = (AppiumBy.ANDROID_UIAUTOMATOR,
                           'new UiSelector().text("Create an account")')
    _error_text = (AppiumBy.ANDROID_UIAUTOMATOR,
                   'new UiSelector().textContains("incorrect")')
    _brand = (AppiumBy.ANDROID_UIAUTOMATOR,
              'new UiSelector().text("AnemoScan")')
    _show_pw_btn = (AppiumBy.ACCESSIBILITY_ID, "Show password")
    _hide_pw_btn = (AppiumBy.ACCESSIBILITY_ID, "Hide password")

    def wait_for_screen(self, timeout: int = 20):
        return self.is_present(self._email_field, timeout=timeout)

    def enter_email(self, email: str):
        self.fill(self._email_field, email)

    def enter_password(self, password: str):
        self.fill(self._password_field, password)

    def tap_sign_in(self):
        self.tap(self._sign_in_btn)

    def tap_create_account(self):
        self.tap(self._create_account_btn)

    def toggle_password_visibility(self):
        if self.is_present(self._show_pw_btn, timeout=3):
            self.tap(self._show_pw_btn)
        else:
            self.tap(self._hide_pw_btn)

    def login(self, email: str, password: str):
        self.enter_email(email)
        self.enter_password(password)
        self.hide_keyboard()
        self.tap_sign_in()

    def get_error(self) -> str:
        if self.is_present(self._error_text, timeout=5):
            return self.get_text(self._error_text)
        return ""

    def is_on_screen(self) -> bool:
        return self.is_present(self._sign_in_btn, timeout=5)

    def brand_visible(self) -> bool:
        return self.is_present(self._brand, timeout=5)
