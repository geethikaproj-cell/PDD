"""Appium capabilities and server configuration for AnemoScan."""
import os

APPIUM_SERVER_URL = os.getenv("APPIUM_URL", "http://127.0.0.1:4723")

# Package name for the Flutter debug APK
PACKAGE = "com.example.frontend"
ACTIVITY = "com.example.frontend.MainActivity"

DESIRED_CAPS = {
    "platformName": "Android",
    "appium:automationName": "UiAutomator2",
    "appium:deviceName": os.getenv("DEVICE_SERIAL", "emulator-5554"),
    "appium:app": os.getenv(
        "APK_FILE",
        "apk/app-debug.apk",
    ),
    "appium:appPackage": PACKAGE,
    "appium:appActivity": ACTIVITY,
    "appium:noReset": False,
    "appium:fullReset": False,
    "appium:newCommandTimeout": 120,
    "appium:autoGrantPermissions": True,
    "appium:skipUnlock": True,
    "appium:ensureWebviewsHavePages": True,
    "appium:nativeWebScreenshot": True,
    "appium:connectHardwareKeyboard": False,
    "appium:uiautomator2ServerLaunchTimeout": 60000,
    "appium:adbExecTimeout": 60000,
}

IMPLICIT_WAIT = 10
EXPLICIT_WAIT = 20
SCREENSHOT_DIR = "screenshots"
LOG_DIR = "logs"
