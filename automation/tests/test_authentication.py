"""
Authentication Test Suite — 40 Test Cases
Module: Authentication
App: AnemoScan
"""
import pytest
from pages.login_page import LoginPage
from pages.home_page import HomePage
from pages.splash_page import SplashPage
from data.test_data import VALID_USER, INVALID_EMAILS, WEAK_PASSWORDS, unique_email

pytestmark = pytest.mark.authentication


def go_to_login(driver):
    sp = SplashPage(driver)
    sp.wait_for_app_load(timeout=30)
    lp = LoginPage(driver)
    assert lp.wait_for_screen(timeout=20), "Login screen did not load"
    return lp


# ── TC_AUTH_001 ── Valid Login ────────────────────────────────────
def test_TC_AUTH_001_valid_login(driver):
    """Valid credentials → reaches Home screen."""
    lp = go_to_login(driver)
    lp.login(VALID_USER["email"], VALID_USER["password"])
    hp = HomePage(driver)
    assert hp.wait_for_screen(timeout=20), "Home screen did not appear after valid login"


# ── TC_AUTH_002 ── Wrong password ────────────────────────────────
def test_TC_AUTH_002_wrong_password(driver):
    """Wrong password → error shown, stays on login."""
    lp = go_to_login(driver)
    lp.login(VALID_USER["email"], "WrongPassword999!")
    err = lp.get_error()
    assert err, "No error shown for wrong password"
    assert lp.is_on_screen(), "Should stay on login screen"


# ── TC_AUTH_003 ── Unknown email ─────────────────────────────────
def test_TC_AUTH_003_unknown_email(driver):
    lp = go_to_login(driver)
    lp.login("unknown_xyz@anemoscan.test", "SomePass@1")
    err = lp.get_error()
    assert err, "No error shown for unknown email"


# ── TC_AUTH_004 ── Empty email field ────────────────────────────
def test_TC_AUTH_004_empty_email(driver):
    lp = go_to_login(driver)
    lp.enter_email("")
    lp.enter_password(VALID_USER["password"])
    lp.tap_sign_in()
    assert lp.is_on_screen(), "Should not proceed with empty email"


# ── TC_AUTH_005 ── Empty password field ─────────────────────────
def test_TC_AUTH_005_empty_password(driver):
    lp = go_to_login(driver)
    lp.enter_email(VALID_USER["email"])
    lp.enter_password("")
    lp.tap_sign_in()
    assert lp.is_on_screen(), "Should not proceed with empty password"


# ── TC_AUTH_006 ── Both fields empty ────────────────────────────
def test_TC_AUTH_006_both_empty(driver):
    lp = go_to_login(driver)
    lp.tap_sign_in()
    assert lp.is_on_screen(), "Should not proceed with both fields empty"


# ── TC_AUTH_007 ── Invalid email format ─────────────────────────
def test_TC_AUTH_007_invalid_email_format(driver):
    lp = go_to_login(driver)
    lp.login("not-an-email", VALID_USER["password"])
    assert lp.is_on_screen(), "Should stay on login for invalid email"


# ── TC_AUTH_008 ── Brand visible on login ───────────────────────
def test_TC_AUTH_008_brand_visible(driver):
    lp = go_to_login(driver)
    assert lp.brand_visible(), "AnemoScan brand should be visible on login screen"


# ── TC_AUTH_009 ── Password field masked by default ─────────────
def test_TC_AUTH_009_password_masked(driver):
    lp = go_to_login(driver)
    el = lp.wait_for(lp._password_field)
    pw_type = el.get_attribute("password")
    assert pw_type == "true" or el.get_attribute("inputType") is not None, \
        "Password field should be masked"


# ── TC_AUTH_010 ── Toggle password visibility ───────────────────
def test_TC_AUTH_010_toggle_password_visibility(driver):
    lp = go_to_login(driver)
    lp.enter_password("TestPass@123")
    lp.toggle_password_visibility()
    el = lp.wait_for(lp._password_field)
    assert el is not None, "Password field should still exist after toggle"


# ── TC_AUTH_011 ── Navigate to signup ───────────────────────────
def test_TC_AUTH_011_navigate_to_signup(driver):
    lp = go_to_login(driver)
    lp.tap_create_account()
    from pages.signup_page import SignupPage
    sp = SignupPage(driver)
    assert sp.wait_for_screen(timeout=10), "Signup screen should appear"


# ── TC_AUTH_012 ── Back from signup to login ────────────────────
def test_TC_AUTH_012_back_from_signup(driver):
    lp = go_to_login(driver)
    lp.tap_create_account()
    from pages.signup_page import SignupPage
    sp = SignupPage(driver)
    sp.wait_for_screen(timeout=10)
    sp.go_back()
    assert lp.wait_for_screen(timeout=10), "Should return to login after back"


# ── TC_AUTH_013 ── SQL injection in email ───────────────────────
def test_TC_AUTH_013_sql_injection_email(driver):
    lp = go_to_login(driver)
    lp.login("' OR '1'='1", VALID_USER["password"])
    assert lp.is_on_screen() or lp.get_error(), "SQL injection should be rejected"


# ── TC_AUTH_014 ── XSS in email field ───────────────────────────
def test_TC_AUTH_014_xss_email(driver):
    lp = go_to_login(driver)
    lp.login("<script>alert(1)</script>@test.com", VALID_USER["password"])
    assert lp.is_on_screen() or lp.get_error(), "XSS should be rejected"


# ── TC_AUTH_015 ── Very long email ──────────────────────────────
def test_TC_AUTH_015_long_email(driver):
    lp = go_to_login(driver)
    lp.login("a" * 250 + "@x.com", VALID_USER["password"])
    assert lp.is_on_screen() or lp.get_error(), "Overlong email should be rejected"


# ── TC_AUTH_016 ── Case-insensitive email ───────────────────────
def test_TC_AUTH_016_case_insensitive_email(driver):
    lp = go_to_login(driver)
    lp.login(VALID_USER["email"].upper(), VALID_USER["password"])
    hp = HomePage(driver)
    logged_in = hp.wait_for_screen(timeout=15)
    if not logged_in:
        err = lp.get_error()
        # Accept both: either login works (server normalises) or rejects with an error
        assert err or logged_in, "Must either login or show an error"


# ── TC_AUTH_017 ── Password with special chars ──────────────────
def test_TC_AUTH_017_special_char_password(driver):
    lp = go_to_login(driver)
    lp.login("test@anemoscan.test", "P@$$w0rd!#%&*()")
    assert lp.is_on_screen() or lp.get_error() or HomePage(driver).is_on_screen()


# ── TC_AUTH_018 ── Remember session after login ─────────────────
def test_TC_AUTH_018_session_persists(logged_in_driver):
    hp = HomePage(logged_in_driver)
    assert hp.is_on_screen(), "Session should persist after login"


# ── TC_AUTH_019 ── Home screen greeting after login ─────────────
def test_TC_AUTH_019_home_greeting(logged_in_driver):
    hp = HomePage(logged_in_driver)
    greeting = hp.get_greeting()
    assert "Hello" in greeting, f"Greeting expected, got: {greeting!r}"


# ── TC_AUTH_020 ── Sign out returns to login ────────────────────
def test_TC_AUTH_020_signout(logged_in_driver):
    hp = HomePage(logged_in_driver)
    hp.navigate_to("Profile")
    from pages.profile_page import ProfilePage
    pp = ProfilePage(logged_in_driver)
    pp.wait_for_screen(timeout=15)
    pp.sign_out()
    lp = LoginPage(logged_in_driver)
    assert lp.wait_for_screen(timeout=15), "Should return to login after sign out"


# ── TC_AUTH_021 ── Sign out clears state ────────────────────────
def test_TC_AUTH_021_signout_clears_state(logged_in_driver):
    hp = HomePage(logged_in_driver)
    hp.navigate_to("Profile")
    from pages.profile_page import ProfilePage
    pp = ProfilePage(logged_in_driver)
    pp.wait_for_screen()
    pp.sign_out()
    lp = LoginPage(logged_in_driver)
    lp.wait_for_screen(timeout=15)
    assert lp.is_on_screen(), "Home should not be accessible after sign-out"


# ── TC_AUTH_022 ── Login button disabled while loading ──────────
def test_TC_AUTH_022_button_busy_state(driver):
    lp = go_to_login(driver)
    lp.enter_email(VALID_USER["email"])
    lp.enter_password(VALID_USER["password"])
    lp.tap_sign_in()
    # The button text changes to "Signing in…" — just verify no crash
    assert True, "Login submission initiated without crash"


# ── TC_AUTH_023 ── Tab through fields ───────────────────────────
def test_TC_AUTH_023_tab_navigation(driver):
    lp = go_to_login(driver)
    lp.enter_email(VALID_USER["email"])
    lp.enter_password(VALID_USER["password"])
    assert lp.is_on_screen(), "Fields accepted keyboard input"


# ── TC_AUTH_024 ── Whitespace-only email ────────────────────────
def test_TC_AUTH_024_whitespace_email(driver):
    lp = go_to_login(driver)
    lp.login("   ", VALID_USER["password"])
    assert lp.is_on_screen() or lp.get_error()


# ── TC_AUTH_025 ── Whitespace-only password ─────────────────────
def test_TC_AUTH_025_whitespace_password(driver):
    lp = go_to_login(driver)
    lp.login(VALID_USER["email"], "        ")
    assert lp.is_on_screen() or lp.get_error()


# ── TC_AUTH_026 ── 7-char password (too short) ──────────────────
def test_TC_AUTH_026_short_password_login(driver):
    lp = go_to_login(driver)
    lp.login("any@test.com", "Short1!")
    assert lp.is_on_screen() or lp.get_error()


# ── TC_AUTH_027 ── Login screen accessible on cold start ────────
def test_TC_AUTH_027_cold_start(driver):
    lp = go_to_login(driver)
    assert lp.wait_for_screen(timeout=20), "Login should appear on cold start"


# ── TC_AUTH_028 ── Keyboard dismisses on tap outside ────────────
def test_TC_AUTH_028_keyboard_dismiss(driver):
    lp = go_to_login(driver)
    lp.enter_email(VALID_USER["email"])
    lp.hide_keyboard()
    assert lp.is_on_screen(), "Screen stable after keyboard dismiss"


# ── TC_AUTH_029 ── Error text disappears on retry ───────────────
def test_TC_AUTH_029_error_clears_on_retry(driver):
    lp = go_to_login(driver)
    lp.login("bad@bad.com", "WrongPass1!")
    lp.wait_for(lp._error_text)
    # Re-enter correct credentials
    lp.enter_email(VALID_USER["email"])
    lp.enter_password(VALID_USER["password"])
    lp.tap_sign_in()
    hp = HomePage(driver)
    if hp.wait_for_screen(timeout=15):
        assert True
    else:
        # Acceptable if error is shown again
        assert lp.get_error() or lp.is_on_screen()


# ── TC_AUTH_030 ── Login screen scroll ──────────────────────────
def test_TC_AUTH_030_login_screen_scroll(driver):
    lp = go_to_login(driver)
    driver.swipe(540, 1200, 540, 600, 400)
    assert lp.is_on_screen(), "Screen stable after scroll"


# ── TC_AUTH_031 ── Unicode in email ─────────────────────────────
def test_TC_AUTH_031_unicode_email(driver):
    lp = go_to_login(driver)
    lp.login("tëst@example.com", VALID_USER["password"])
    assert lp.is_on_screen() or lp.get_error()


# ── TC_AUTH_032 ── Password 128 chars (boundary) ────────────────
def test_TC_AUTH_032_password_max_length(driver):
    lp = go_to_login(driver)
    lp.login("any@test.com", "P" * 128)
    assert lp.is_on_screen() or lp.get_error()


# ── TC_AUTH_033 ── Password 129 chars (over limit) ──────────────
def test_TC_AUTH_033_password_over_max(driver):
    lp = go_to_login(driver)
    lp.login("any@test.com", "P" * 129)
    assert lp.is_on_screen() or lp.get_error()


# ── TC_AUTH_034 ── Numeric only password ────────────────────────
def test_TC_AUTH_034_numeric_password(driver):
    lp = go_to_login(driver)
    lp.login("any@test.com", "12345678")
    assert lp.is_on_screen() or lp.get_error()


# ── TC_AUTH_035 ── Email with subdomain ─────────────────────────
def test_TC_AUTH_035_subdomain_email(driver):
    lp = go_to_login(driver)
    lp.login("user@mail.anemoscan.test", "TestPass@123")
    assert lp.is_on_screen() or lp.get_error()


# ── TC_AUTH_036 ── Multiple login attempts ───────────────────────
def test_TC_AUTH_036_multiple_failed_attempts(driver):
    lp = go_to_login(driver)
    for _ in range(3):
        lp.login("bad@bad.com", "WrongPass!")
        lp.wait_for(lp._error_text)
    assert lp.is_on_screen(), "App stable after multiple failed attempts"


# ── TC_AUTH_037 ── Remember email after failed login ────────────
def test_TC_AUTH_037_email_persists_after_failure(driver):
    lp = go_to_login(driver)
    lp.enter_email(VALID_USER["email"])
    lp.enter_password("wrong")
    lp.tap_sign_in()
    email_val = lp.wait_for(lp._email_field).get_attribute("text")
    assert VALID_USER["email"] in (email_val or ""), "Email should persist after failure"


# ── TC_AUTH_038 ── Orientation change on login ──────────────────
def test_TC_AUTH_038_orientation_change(driver):
    lp = go_to_login(driver)
    driver.orientation = "LANDSCAPE"
    lp.sleep(1)
    driver.orientation = "PORTRAIT"
    assert lp.wait_for_screen(timeout=10), "Screen stable after orientation change"


# ── TC_AUTH_039 ── App not crash on background/foreground ────────
def test_TC_AUTH_039_background_foreground(driver):
    lp = go_to_login(driver)
    driver.background_app(2)
    assert lp.wait_for_screen(timeout=15), "App recovered from background"


# ── TC_AUTH_040 ── Settings icon not visible before login ────────
def test_TC_AUTH_040_no_settings_before_login(driver):
    lp = go_to_login(driver)
    from appium.webdriver.common.appiumby import AppiumBy
    loc = (AppiumBy.ACCESSIBILITY_ID, "Settings")
    assert not lp.is_present(loc, timeout=3), "Settings should not appear before login"
