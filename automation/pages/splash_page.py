"""SplashScreen POM."""
from pages.base_page import BasePage


class SplashPage(BasePage):
    # AnemoScan brand is visible on splash
    _brand_text = None  # Flutter splash may animate; wait for login screen

    def wait_for_app_load(self, timeout: int = 30):
        """Wait until the login screen or main screen appears."""
        # The splash auto-navigates; we detect the email field or home
        from pages.login_page import LoginPage
        lp = LoginPage(self.driver)
        return lp.wait_for_screen(timeout=timeout)
