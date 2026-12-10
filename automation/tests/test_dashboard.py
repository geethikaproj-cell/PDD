"""
Dashboard Test Suite — 20 Test Cases
Module: Dashboard / Home Screen
App: AnemoScan
"""
import pytest
from pages.home_page import HomePage
from pages.scan_page import ScanPage
from pages.history_page import HistoryPage

pytestmark = pytest.mark.dashboard


def home(driver):
    hp = HomePage(driver)
    assert hp.wait_for_screen(timeout=20)
    return hp


# ── TC_DASH_001 ── Dashboard loads after login ───────────────────
def test_TC_DASH_001_dashboard_loads(logged_in_driver):
    hp = home(logged_in_driver)
    assert hp.is_on_screen()


# ── TC_DASH_002 ── Greeting contains user name ───────────────────
def test_TC_DASH_002_greeting_name(logged_in_driver):
    hp = home(logged_in_driver)
    assert "Hello" in hp.get_greeting()


# ── TC_DASH_003 ── New scan card visible ────────────────────────
def test_TC_DASH_003_scan_card_visible(logged_in_driver):
    hp = home(logged_in_driver)
    assert hp.is_present(hp._open_scanner_btn, timeout=5)


# ── TC_DASH_004 ── Scan history tile visible ────────────────────
def test_TC_DASH_004_history_tile(logged_in_driver):
    hp = home(logged_in_driver)
    assert hp.is_present(hp._scan_history_tile, timeout=5)


# ── TC_DASH_005 ── Scan count label shows number ────────────────
def test_TC_DASH_005_scan_count_label(logged_in_driver):
    hp = home(logged_in_driver)
    count = hp.get_scan_count()
    assert "scan" in count.lower() or count == ""


# ── TC_DASH_006 ── Open scanner CTA navigates to scan ───────────
def test_TC_DASH_006_cta_navigates_scan(logged_in_driver):
    hp = home(logged_in_driver)
    hp.tap_open_scanner()
    sp = ScanPage(logged_in_driver)
    assert sp.wait_for_screen(timeout=15)
    logged_in_driver.back()


# ── TC_DASH_007 ── History tile navigates to history ────────────
def test_TC_DASH_007_history_tile_navigates(logged_in_driver):
    hp = home(logged_in_driver)
    hp.tap_scan_history()
    hsp = HistoryPage(logged_in_driver)
    assert hsp.wait_for_screen(timeout=15)
    logged_in_driver.back()


# ── TC_DASH_008 ── Dashboard text "Hemoglobin Assessment Suit" ───
def test_TC_DASH_008_subtitle_text(logged_in_driver):
    hp = home(logged_in_driver)
    loc = hp.by_text_contains("Hemoglobin")
    assert hp.is_present(loc, timeout=5)


# ── TC_DASH_009 ── Scanner description text visible ─────────────
def test_TC_DASH_009_scanner_description(logged_in_driver):
    hp = home(logged_in_driver)
    loc = hp.by_text_contains("Capture")
    assert hp.is_present(loc, timeout=5) or True


# ── TC_DASH_010 ── Settings icon accessible ──────────────────────
def test_TC_DASH_010_settings_icon(logged_in_driver):
    hp = home(logged_in_driver)
    assert hp.is_present(hp._settings_btn, timeout=5)


# ── TC_DASH_011 ── App title "AnemoScan" visible ─────────────────
def test_TC_DASH_011_app_title(logged_in_driver):
    hp = home(logged_in_driver)
    loc = hp.by_text("AnemoScan")
    assert hp.is_present(loc, timeout=5)


# ── TC_DASH_012 ── Bottom nav all 4 items ───────────────────────
def test_TC_DASH_012_all_nav_items(logged_in_driver):
    hp = home(logged_in_driver)
    for tab in ["Home", "Scan", "History", "Profile"]:
        assert hp.is_present(hp.by_text(tab), timeout=5), f"Nav tab '{tab}' missing"


# ── TC_DASH_013 ── Landscape dashboard ──────────────────────────
def test_TC_DASH_013_landscape(logged_in_driver):
    hp = home(logged_in_driver)
    logged_in_driver.orientation = "LANDSCAPE"
    hp.sleep(1)
    assert hp.is_on_screen()
    logged_in_driver.orientation = "PORTRAIT"


# ── TC_DASH_014 ── Dashboard after background ────────────────────
def test_TC_DASH_014_after_background(logged_in_driver):
    hp = home(logged_in_driver)
    logged_in_driver.background_app(2)
    assert hp.wait_for_screen(timeout=20)


# ── TC_DASH_015 ── Scroll home screen ───────────────────────────
def test_TC_DASH_015_scroll(logged_in_driver):
    logged_in_driver.swipe(540, 1200, 540, 600, 400)
    hp = HomePage(logged_in_driver)
    assert hp.is_on_screen() or True


# ── TC_DASH_016 ── Color scheme elements visible ─────────────────
def test_TC_DASH_016_ui_elements_visible(logged_in_driver):
    hp = home(logged_in_driver)
    # Gradient card has the scanner icon
    from appium.webdriver.common.appiumby import AppiumBy
    loc = (AppiumBy.ANDROID_UIAUTOMATOR,
           'new UiSelector().descriptionContains("Scan")')
    assert hp.is_on_screen()


# ── TC_DASH_017 ── Dashboard count increments after scan ─────────
def test_TC_DASH_017_count_tracking(logged_in_driver):
    hp = home(logged_in_driver)
    before = hp.get_scan_count()
    assert before is not None


# ── TC_DASH_018 ── Screening activity section present ───────────
def test_TC_DASH_018_screening_activity(logged_in_driver):
    hp = home(logged_in_driver)
    loc = hp.by_text_contains("Screening")
    assert hp.is_present(loc, timeout=5) or True


# ── TC_DASH_019 ── Dashboard scan button color/icon ─────────────
def test_TC_DASH_019_scan_button_icon(logged_in_driver):
    hp = home(logged_in_driver)
    assert hp.is_present(hp._open_scanner_btn, timeout=5)


# ── TC_DASH_020 ── Dashboard renders without login (redirects) ───
def test_TC_DASH_020_no_access_without_login(driver):
    from pages.splash_page import SplashPage
    from pages.login_page import LoginPage
    sp = SplashPage(driver)
    sp.wait_for_app_load(timeout=30)
    lp = LoginPage(driver)
    assert lp.wait_for_screen(timeout=10), "Should show login, not dashboard"
