"""Pytest configuration, fixtures, and hooks for AnemoScan E2E suite."""
import os
import logging
import pytest
from datetime import datetime

from drivers.driver_factory import create_driver, quit_driver
from config.appium_config import SCREENSHOT_DIR, LOG_DIR

os.makedirs(SCREENSHOT_DIR, exist_ok=True)
os.makedirs(LOG_DIR, exist_ok=True)
os.makedirs("../test-results", exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s — %(message)s",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler(os.path.join(LOG_DIR, "test-run.log"), encoding="utf-8"),
    ],
)
logger = logging.getLogger("conftest")


@pytest.fixture(scope="function")
def driver():
    """Create a fresh Appium driver for each test."""
    d = create_driver()
    yield d
    quit_driver(d)


@pytest.fixture(scope="module")
def driver_module():
    """Shared driver across all tests in a module (faster)."""
    d = create_driver()
    yield d
    quit_driver(d)


@pytest.fixture
def logged_in_driver(driver):
    """Driver with a pre-logged-in session using test credentials."""
    from pages.login_page import LoginPage
    from pages.splash_page import SplashPage
    from data.test_data import VALID_USER

    sp = SplashPage(driver)
    sp.wait_for_app_load(timeout=30)

    lp = LoginPage(driver)
    lp.login(VALID_USER["email"], VALID_USER["password"])
    from pages.home_page import HomePage
    hp = HomePage(driver)
    hp.wait_for_screen(timeout=20)
    yield driver


# ── Screenshot on failure ────────────────────────────────────────
@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    rep = outcome.get_result()

    if rep.when == "call" and rep.failed:
        driver = item.funcargs.get("driver") or item.funcargs.get("logged_in_driver") or \
                 item.funcargs.get("driver_module")
        if driver:
            ts = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
            test_name = item.name.replace("/", "_").replace(":", "_")
            path = os.path.join(SCREENSHOT_DIR, f"FAIL_{test_name}_{ts}.png")
            try:
                driver.save_screenshot(path)
                logger.error("Failure screenshot: %s", path)
            except Exception as exc:
                logger.warning("Could not save failure screenshot: %s", exc)
