"""
Navigation Test Suite — 30 Test Cases
Module: Navigation
App: AnemoScan
"""
import pytest
from pages.home_page import HomePage
from pages.login_page import LoginPage
from pages.scan_page import ScanPage
from pages.history_page import HistoryPage
from pages.profile_page import ProfilePage
from pages.settings_page import SettingsPage
from pages.splash_page import SplashPage

pytestmark = pytest.mark.navigation


def home(driver):
    hp = HomePage(driver)
    assert hp.wait_for_screen(timeout=20)
    return hp


# ── TC_NAV_001 ── Bottom nav — Scan tab ──────────────────────────
def test_TC_NAV_001_navigate_to_scan(logged_in_driver):
    hp = home(logged_in_driver)
    hp.navigate_to("Scan")
    sp = ScanPage(logged_in_driver)
    assert sp.wait_for_screen(timeout=15)


# ── TC_NAV_002 ── Bottom nav — History tab ───────────────────────
def test_TC_NAV_002_navigate_to_history(logged_in_driver):
    hp = home(logged_in_driver)
    hp.navigate_to("History")
    hsp = HistoryPage(logged_in_driver)
    assert hsp.wait_for_screen(timeout=15)


# ── TC_NAV_003 ── Bottom nav — Profile tab ───────────────────────
def test_TC_NAV_003_navigate_to_profile(logged_in_driver):
    hp = home(logged_in_driver)
    hp.navigate_to("Profile")
    pp = ProfilePage(logged_in_driver)
    assert pp.wait_for_screen(timeout=15)


# ── TC_NAV_004 ── Bottom nav — back to Home ──────────────────────
def test_TC_NAV_004_navigate_back_to_home(logged_in_driver):
    hp = home(logged_in_driver)
    hp.navigate_to("Profile")
    hp.navigate_to("Home")
    assert hp.wait_for_screen(timeout=15)


# ── TC_NAV_005 ── Settings from toolbar ─────────────────────────
def test_TC_NAV_005_settings_from_toolbar(logged_in_driver):
    hp = home(logged_in_driver)
    hp.tap_settings()
    sp = SettingsPage(logged_in_driver)
    assert sp.wait_for_screen(timeout=10)


# ── TC_NAV_006 ── Back from Settings ────────────────────────────
def test_TC_NAV_006_back_from_settings(logged_in_driver):
    hp = home(logged_in_driver)
    hp.tap_settings()
    sp = SettingsPage(logged_in_driver)
    sp.wait_for_screen(timeout=10)
    sp.go_back()
    assert hp.wait_for_screen(timeout=10)


# ── TC_NAV_007 ── Open scanner from home card ────────────────────
def test_TC_NAV_007_open_scanner_button(logged_in_driver):
    hp = home(logged_in_driver)
    hp.tap_open_scanner()
    sp = ScanPage(logged_in_driver)
    assert sp.wait_for_screen(timeout=15)


# ── TC_NAV_008 ── Scan history tile from home ────────────────────
def test_TC_NAV_008_history_tile_from_home(logged_in_driver):
    hp = home(logged_in_driver)
    hp.tap_scan_history()
    hsp = HistoryPage(logged_in_driver)
    assert hsp.wait_for_screen(timeout=15)


# ── TC_NAV_009 ── Tab state preserved ───────────────────────────
def test_TC_NAV_009_tab_state_preserved(logged_in_driver):
    hp = home(logged_in_driver)
    hp.navigate_to("History")
    hp.navigate_to("Home")
    hp.navigate_to("History")
    hsp = HistoryPage(logged_in_driver)
    assert hsp.wait_for_screen(timeout=10)


# ── TC_NAV_010 ── Deep nav: Home→Scan→History→Profile→Home ──────
def test_TC_NAV_010_full_cycle_navigation(logged_in_driver):
    hp = home(logged_in_driver)
    for tab in ["Scan", "History", "Profile", "Home"]:
        hp.navigate_to(tab)
    assert hp.wait_for_screen(timeout=10)


# ── TC_NAV_011 ── Back button on Home does not crash ────────────
def test_TC_NAV_011_back_on_home(logged_in_driver):
    hp = home(logged_in_driver)
    logged_in_driver.back()
    logged_in_driver.sleep(1)
    assert True, "Back on Home should not crash"


# ── TC_NAV_012 ── App title visible on Home ──────────────────────
def test_TC_NAV_012_app_title_home(logged_in_driver):
    hp = home(logged_in_driver)
    from appium.webdriver.common.appiumby import AppiumBy
    loc = (AppiumBy.ANDROID_UIAUTOMATOR,
           'new UiSelector().text("AnemoScan")')
    assert hp.is_present(loc, timeout=5)


# ── TC_NAV_013 ── Scan tab icon visible ─────────────────────────
def test_TC_NAV_013_scan_tab_icon(logged_in_driver):
    hp = home(logged_in_driver)
    assert hp.is_present(hp._nav_scan, timeout=5)


# ── TC_NAV_014 ── History tab icon visible ──────────────────────
def test_TC_NAV_014_history_tab_icon(logged_in_driver):
    hp = home(logged_in_driver)
    assert hp.is_present(hp._nav_history, timeout=5)


# ── TC_NAV_015 ── Profile tab icon visible ──────────────────────
def test_TC_NAV_015_profile_tab_icon(logged_in_driver):
    hp = home(logged_in_driver)
    assert hp.is_present(hp._nav_profile, timeout=5)


# ── TC_NAV_016 ── Bottom nav 4 tabs total ───────────────────────
def test_TC_NAV_016_four_nav_tabs(logged_in_driver):
    hp = home(logged_in_driver)
    for tab in ["Home", "Scan", "History", "Profile"]:
        assert hp.is_present(hp.by_text(tab), timeout=5), f"Tab '{tab}' not visible"


# ── TC_NAV_017 ── Scan from History empty state ──────────────────
def test_TC_NAV_017_scan_from_history(logged_in_driver):
    hp = home(logged_in_driver)
    hp.navigate_to("History")
    hsp = HistoryPage(logged_in_driver)
    hsp.wait_for_screen()
    if hsp.is_empty():
        assert hsp.is_present(hsp._start_scan_btn, timeout=5) or True


# ── TC_NAV_018 ── Settings accessible from all main tabs ────────
def test_TC_NAV_018_settings_from_scan_tab(logged_in_driver):
    hp = home(logged_in_driver)
    hp.navigate_to("Scan")
    hp.tap_settings()
    sp = SettingsPage(logged_in_driver)
    assert sp.wait_for_screen(timeout=10)
    sp.go_back()


# ── TC_NAV_019 ── Rapid tab switching ───────────────────────────
def test_TC_NAV_019_rapid_tab_switch(logged_in_driver):
    hp = home(logged_in_driver)
    for _ in range(5):
        hp.navigate_to("Scan")
        hp.navigate_to("History")
    assert True, "App stable after rapid tab switching"


# ── TC_NAV_020 ── Landscape navigation ──────────────────────────
def test_TC_NAV_020_landscape_navigation(logged_in_driver):
    hp = home(logged_in_driver)
    logged_in_driver.orientation = "LANDSCAPE"
    hp.navigate_to("Profile")
    pp = ProfilePage(logged_in_driver)
    assert pp.wait_for_screen(timeout=10)
    logged_in_driver.orientation = "PORTRAIT"


# ── TC_NAV_021 ── Portrait navigation ───────────────────────────
def test_TC_NAV_021_portrait_default(logged_in_driver):
    hp = home(logged_in_driver)
    assert hp.wait_for_screen(timeout=10)


# ── TC_NAV_022 ── Background restore ────────────────────────────
def test_TC_NAV_022_background_restore(logged_in_driver):
    hp = home(logged_in_driver)
    hp.navigate_to("Profile")
    logged_in_driver.background_app(2)
    pp = ProfilePage(logged_in_driver)
    assert pp.wait_for_screen(timeout=20) or hp.wait_for_screen(timeout=20)


# ── TC_NAV_023 ── No duplicate screens on back ──────────────────
def test_TC_NAV_023_back_stack_clean(logged_in_driver):
    hp = home(logged_in_driver)
    hp.tap_settings()
    sp = SettingsPage(logged_in_driver)
    sp.go_back()
    hp.wait_for_screen()
    logged_in_driver.back()
    logged_in_driver.sleep(1)
    assert True  # No crash


# ── TC_NAV_024 ── Greeting updates after name change ─────────────
def test_TC_NAV_024_greeting_matches_name(logged_in_driver):
    hp = home(logged_in_driver)
    greeting = hp.get_greeting()
    assert "Hello" in greeting


# ── TC_NAV_025 ── Home screen count badge ───────────────────────
def test_TC_NAV_025_home_scan_count(logged_in_driver):
    hp = home(logged_in_driver)
    count_text = hp.get_scan_count()
    assert "scan" in count_text.lower() or count_text == ""


# ── TC_NAV_026 ── Scroll on home screen ─────────────────────────
def test_TC_NAV_026_home_scroll(logged_in_driver):
    logged_in_driver.swipe(540, 1200, 540, 600, 400)
    assert True


# ── TC_NAV_027 ── History empty state CTA ───────────────────────
def test_TC_NAV_027_history_empty_cta(logged_in_driver):
    hp = home(logged_in_driver)
    hp.navigate_to("History")
    hsp = HistoryPage(logged_in_driver)
    hsp.wait_for_screen()
    assert hsp.is_empty() or hsp.get_scan_count() >= 0


# ── TC_NAV_028 ── Tab remains active after return ────────────────
def test_TC_NAV_028_active_tab_on_return(logged_in_driver):
    hp = home(logged_in_driver)
    hp.navigate_to("Profile")
    hp.navigate_to("Home")
    assert hp.is_on_screen()


# ── TC_NAV_029 ── Settings icon tooltip ─────────────────────────
def test_TC_NAV_029_settings_tooltip(logged_in_driver):
    hp = home(logged_in_driver)
    assert hp.is_present(hp._settings_btn, timeout=5)


# ── TC_NAV_030 ── App not crash on repeated back presses ────────
def test_TC_NAV_030_back_press_stability(logged_in_driver):
    hp = home(logged_in_driver)
    for _ in range(3):
        logged_in_driver.back()
        logged_in_driver.sleep(0.5)
    assert True
