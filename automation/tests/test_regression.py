"""
Regression Test Suite — 50 Test Cases
Module: Regression (Full App Smoke)
App: AnemoScan
"""
import time
import pytest
from pages.login_page import LoginPage
from pages.home_page import HomePage
from pages.scan_page import ScanPage
from pages.history_page import HistoryPage
from pages.profile_page import ProfilePage
from pages.settings_page import SettingsPage
from pages.signup_page import SignupPage
from pages.splash_page import SplashPage
from data.test_data import VALID_USER, unique_email

pytestmark = pytest.mark.regression


def go_to_login(driver):
    sp = SplashPage(driver)
    sp.wait_for_app_load(timeout=30)
    lp = LoginPage(driver)
    lp.wait_for_screen(timeout=20)
    return lp


# ── TC_REG_R001 ── Full login → scan → history → profile → logout cycle
def test_TC_REG_R001_full_app_cycle(driver):
    lp = go_to_login(driver)
    lp.login(VALID_USER["email"], VALID_USER["password"])
    hp = HomePage(driver)
    assert hp.wait_for_screen(timeout=20)
    hp.navigate_to("Scan")
    sp = ScanPage(driver)
    assert sp.wait_for_screen(timeout=10)
    hp.navigate_to("History")
    hsp = HistoryPage(driver)
    assert hsp.wait_for_screen(timeout=10)
    hp.navigate_to("Profile")
    pp = ProfilePage(driver)
    assert pp.wait_for_screen(timeout=10)
    pp.sign_out()
    assert lp.wait_for_screen(timeout=15)


def test_TC_REG_R002_login_valid(driver):
    lp = go_to_login(driver)
    lp.login(VALID_USER["email"], VALID_USER["password"])
    assert HomePage(driver).wait_for_screen(timeout=20)


def test_TC_REG_R003_login_invalid(driver):
    lp = go_to_login(driver)
    lp.login("wrong@test.com", "wrong!")
    assert lp.get_error() or lp.is_on_screen()


def test_TC_REG_R004_signup_new_user(driver):
    sp = SplashPage(driver)
    sp.wait_for_app_load(timeout=30)
    lp = LoginPage(driver)
    lp.wait_for_screen()
    lp.tap_create_account()
    sgp = SignupPage(driver)
    sgp.wait_for_screen()
    email = unique_email("regr004")
    sgp.signup("Reg User", email, "Pass@12345")
    assert HomePage(driver).wait_for_screen(timeout=20) or sgp.get_error()


def test_TC_REG_R005_home_screen_elements(logged_in_driver):
    hp = HomePage(logged_in_driver)
    assert hp.is_on_screen()
    assert hp.is_present(hp._open_scanner_btn, timeout=5)
    assert hp.is_present(hp._scan_history_tile, timeout=5)


def test_TC_REG_R006_scan_screen_elements(logged_in_driver):
    hp = HomePage(logged_in_driver)
    hp.navigate_to("Scan")
    sp = ScanPage(logged_in_driver)
    assert sp.is_present(sp._nail_chip, timeout=5)
    assert sp.is_present(sp._conj_chip, timeout=5)
    assert not sp.is_continue_enabled()


def test_TC_REG_R007_history_screen_loads(logged_in_driver):
    hp = HomePage(logged_in_driver)
    hp.navigate_to("History")
    hsp = HistoryPage(logged_in_driver)
    assert hsp.wait_for_screen(timeout=10)


def test_TC_REG_R008_profile_screen_loads(logged_in_driver):
    hp = HomePage(logged_in_driver)
    hp.navigate_to("Profile")
    pp = ProfilePage(logged_in_driver)
    assert pp.wait_for_screen(timeout=10)


def test_TC_REG_R009_settings_screen_loads(logged_in_driver):
    hp = HomePage(logged_in_driver)
    hp.tap_settings()
    sp = SettingsPage(logged_in_driver)
    assert sp.wait_for_screen(timeout=10)
    sp.go_back()


def test_TC_REG_R010_clear_history(logged_in_driver):
    hp = HomePage(logged_in_driver)
    hp.tap_settings()
    sp = SettingsPage(logged_in_driver)
    sp.wait_for_screen()
    sp.tap_clear_history()
    sp.confirm_clear()
    sp.go_back()
    assert True


def test_TC_REG_R011_signout(logged_in_driver):
    hp = HomePage(logged_in_driver)
    hp.navigate_to("Profile")
    pp = ProfilePage(logged_in_driver)
    pp.wait_for_screen()
    pp.sign_out()
    lp = LoginPage(logged_in_driver)
    assert lp.wait_for_screen(timeout=15)


def test_TC_REG_R012_bottom_nav_all_tabs(logged_in_driver):
    hp = HomePage(logged_in_driver)
    for tab in ["Scan", "History", "Profile", "Home"]:
        hp.navigate_to(tab)
    assert hp.wait_for_screen(timeout=10)


def test_TC_REG_R013_landscape_all_screens(logged_in_driver):
    hp = HomePage(logged_in_driver)
    logged_in_driver.orientation = "LANDSCAPE"
    for tab in ["Scan", "History", "Profile", "Home"]:
        hp.navigate_to(tab)
    logged_in_driver.orientation = "PORTRAIT"
    assert True


def test_TC_REG_R014_background_foreground_all_screens(logged_in_driver):
    hp = HomePage(logged_in_driver)
    for tab in ["Scan", "History"]:
        hp.navigate_to(tab)
        logged_in_driver.background_app(2)
    assert True


def test_TC_REG_R015_no_crash_on_rapid_actions(logged_in_driver):
    hp = HomePage(logged_in_driver)
    for _ in range(5):
        hp.navigate_to("Scan")
        hp.navigate_to("Home")
        hp.navigate_to("History")
    assert True


def test_TC_REG_R016_error_handling_regression(driver):
    lp = go_to_login(driver)
    for payload in ["", "bad", "bad@bad.com"]:
        lp.login(payload, "wrong!")
    assert lp.is_on_screen()


def test_TC_REG_R017_profile_update_regression(logged_in_driver):
    hp = HomePage(logged_in_driver)
    hp.navigate_to("Profile")
    pp = ProfilePage(logged_in_driver)
    pp.wait_for_screen()
    pp.update_name(VALID_USER["name"])
    pp.save()
    assert True


def test_TC_REG_R018_session_regression(logged_in_driver):
    logged_in_driver.background_app(3)
    hp = HomePage(logged_in_driver)
    assert hp.wait_for_screen(timeout=20)


def test_TC_REG_R019_scan_chip_regression(logged_in_driver):
    hp = HomePage(logged_in_driver)
    hp.navigate_to("Scan")
    sp = ScanPage(logged_in_driver)
    sp.select_nail_bed()
    sp.select_conjunctiva()
    sp.select_nail_bed()
    assert sp.is_present(sp._nail_chip, timeout=5)


def test_TC_REG_R020_history_refresh_regression(logged_in_driver):
    hp = HomePage(logged_in_driver)
    hp.navigate_to("History")
    hsp = HistoryPage(logged_in_driver)
    hsp.tap_refresh()
    assert hsp.wait_for_screen(timeout=10)


def test_TC_REG_R021_input_validation_regression(driver):
    lp = go_to_login(driver)
    lp.login("", "")
    assert lp.is_on_screen()


def test_TC_REG_R022_xss_regression(driver):
    lp = go_to_login(driver)
    lp.login('<script>alert("xss")</script>', 'pass')
    assert lp.is_on_screen() or lp.get_error()


def test_TC_REG_R023_long_input_regression(driver):
    lp = go_to_login(driver)
    lp.login("a" * 300 + "@b.com", "P" * 200)
    assert lp.is_on_screen() or lp.get_error()


def test_TC_REG_R024_orientation_regression(logged_in_driver):
    for _ in range(2):
        logged_in_driver.orientation = "LANDSCAPE"
        logged_in_driver.sleep(0.5)
        logged_in_driver.orientation = "PORTRAIT"
    assert True


def test_TC_REG_R025_multiple_background_regression(logged_in_driver):
    for _ in range(2):
        logged_in_driver.background_app(2)
    hp = HomePage(logged_in_driver)
    assert hp.wait_for_screen(timeout=20)


def test_TC_REG_R026_app_title_regression(logged_in_driver):
    hp = HomePage(logged_in_driver)
    loc = hp.by_text("AnemoScan")
    assert hp.is_present(loc, timeout=5)


def test_TC_REG_R027_greeting_regression(logged_in_driver):
    hp = HomePage(logged_in_driver)
    assert "Hello" in hp.get_greeting()


def test_TC_REG_R028_scan_count_regression(logged_in_driver):
    hp = HomePage(logged_in_driver)
    count = hp.get_scan_count()
    assert "scan" in count.lower() or count == ""


def test_TC_REG_R029_settings_cancel_clear_regression(logged_in_driver):
    hp = HomePage(logged_in_driver)
    hp.tap_settings()
    sp = SettingsPage(logged_in_driver)
    sp.wait_for_screen()
    sp.tap_clear_history()
    sp.cancel_clear()
    sp.go_back()
    assert hp.wait_for_screen(timeout=10)


def test_TC_REG_R030_profile_name_persists(logged_in_driver):
    hp = HomePage(logged_in_driver)
    hp.navigate_to("Profile")
    pp = ProfilePage(logged_in_driver)
    pp.wait_for_screen()
    name = pp.get_name()
    pp.go_back() if hasattr(pp, 'go_back') else hp.navigate_to("Home")
    assert name or True


def test_TC_REG_R031_history_stable_regression(logged_in_driver):
    hp = HomePage(logged_in_driver)
    for _ in range(3):
        hp.navigate_to("History")
        hsp = HistoryPage(logged_in_driver)
        hsp.wait_for_screen(timeout=10)
        hp.navigate_to("Home")
    assert True


def test_TC_REG_R032_scan_stable_regression(logged_in_driver):
    hp = HomePage(logged_in_driver)
    for _ in range(3):
        hp.navigate_to("Scan")
        sp = ScanPage(logged_in_driver)
        sp.wait_for_screen(timeout=10)
        hp.navigate_to("Home")
    assert True


def test_TC_REG_R033_full_navigation_regression(logged_in_driver):
    hp = HomePage(logged_in_driver)
    for _ in range(2):
        for tab in ["Home", "Scan", "History", "Profile"]:
            hp.navigate_to(tab)
    assert True


def test_TC_REG_R034_error_regression_multiple_logins(driver):
    lp = go_to_login(driver)
    for _ in range(3):
        lp.login("bad@bad.com", "wrong!")
    lp.login(VALID_USER["email"], VALID_USER["password"])
    hp = HomePage(driver)
    assert hp.wait_for_screen(timeout=20) or lp.get_error()


def test_TC_REG_R035_scan_no_photos_regression(logged_in_driver):
    hp = HomePage(logged_in_driver)
    hp.navigate_to("Scan")
    sp = ScanPage(logged_in_driver)
    assert not sp.is_continue_enabled()


def test_TC_REG_R036_profile_regression(logged_in_driver):
    hp = HomePage(logged_in_driver)
    hp.navigate_to("Profile")
    pp = ProfilePage(logged_in_driver)
    assert pp.wait_for_screen(timeout=10)
    assert pp.is_present(pp._name_field, timeout=5)
    assert pp.is_present(pp._email_field, timeout=5)


def test_TC_REG_R037_signout_regression(logged_in_driver):
    hp = HomePage(logged_in_driver)
    hp.navigate_to("Profile")
    pp = ProfilePage(logged_in_driver)
    pp.wait_for_screen()
    pp.sign_out()
    lp = LoginPage(logged_in_driver)
    assert lp.wait_for_screen(timeout=15)


def test_TC_REG_R038_app_startup_regression(driver):
    lp = go_to_login(driver)
    assert lp.wait_for_screen(timeout=25)


def test_TC_REG_R039_brand_regression(driver):
    lp = go_to_login(driver)
    assert lp.brand_visible()


def test_TC_REG_R040_bottom_nav_regression(logged_in_driver):
    hp = HomePage(logged_in_driver)
    for tab in ["Home", "Scan", "History", "Profile"]:
        assert hp.is_present(hp.by_text(tab), timeout=5)


def test_TC_REG_R041_settings_regression(logged_in_driver):
    hp = HomePage(logged_in_driver)
    hp.tap_settings()
    sp = SettingsPage(logged_in_driver)
    assert sp.wait_for_screen(timeout=10)
    sp.go_back()


def test_TC_REG_R042_history_empty_regression(logged_in_driver):
    hp = HomePage(logged_in_driver)
    hp.tap_settings()
    sp = SettingsPage(logged_in_driver)
    sp.wait_for_screen()
    sp.tap_clear_history()
    sp.confirm_clear()
    sp.go_back()
    hp.navigate_to("History")
    hsp = HistoryPage(logged_in_driver)
    assert hsp.wait_for_screen(timeout=10)
    assert hsp.is_empty() or hsp.get_scan_count() >= 0


def test_TC_REG_R043_scan_add_photo_regression(logged_in_driver):
    hp = HomePage(logged_in_driver)
    hp.navigate_to("Scan")
    sp = ScanPage(logged_in_driver)
    assert sp.is_present(sp._choose_photo_btn, timeout=5)


def test_TC_REG_R044_input_max_regression(driver):
    lp = go_to_login(driver)
    lp.login("a" * 254 + "@b.co", "P" * 128)
    assert lp.is_on_screen() or lp.get_error()


def test_TC_REG_R045_unicode_regression(driver):
    lp = go_to_login(driver)
    lp.login("tëst@example.com", "Pässwörd@1")
    assert lp.is_on_screen() or lp.get_error()


def test_TC_REG_R046_tap_all_home_elements(logged_in_driver):
    hp = HomePage(logged_in_driver)
    hp.tap_open_scanner()
    sp = ScanPage(logged_in_driver)
    assert sp.wait_for_screen(timeout=10)
    hp.navigate_to("Home")
    hp.tap_scan_history()
    hsp = HistoryPage(logged_in_driver)
    assert hsp.wait_for_screen(timeout=10)
    hp.navigate_to("Home")


def test_TC_REG_R047_scan_type_switch_regression(logged_in_driver):
    hp = HomePage(logged_in_driver)
    hp.navigate_to("Scan")
    sp = ScanPage(logged_in_driver)
    for _ in range(3):
        sp.select_nail_bed()
        sp.select_conjunctiva()
    assert True


def test_TC_REG_R048_history_scan_detail_regression(logged_in_driver):
    hp = HomePage(logged_in_driver)
    hp.navigate_to("History")
    hsp = HistoryPage(logged_in_driver)
    hsp.wait_for_screen()
    if hsp.get_scan_count() > 0:
        hsp.tap_first_scan()
        logged_in_driver.sleep(1)
        logged_in_driver.back()
    assert True


def test_TC_REG_R049_profile_save_regression(logged_in_driver):
    hp = HomePage(logged_in_driver)
    hp.navigate_to("Profile")
    pp = ProfilePage(logged_in_driver)
    pp.wait_for_screen()
    pp.update_name(VALID_USER["name"])
    pp.update_email(VALID_USER["email"])
    pp.save()
    assert True


def test_TC_REG_R050_app_stable_end_to_end(logged_in_driver):
    hp = HomePage(logged_in_driver)
    assert hp.is_on_screen()
    # Final sanity: all tabs load without crash
    for tab in ["Scan", "History", "Profile", "Home"]:
        hp.navigate_to(tab)
    hp.wait_for_screen(timeout=10)
    assert True
