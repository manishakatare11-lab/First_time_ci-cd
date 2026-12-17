
import os
import re
import logging
import base64

from pathlib import Path
from datetime import datetime

import pytest
import pytest_html

from selenium import webdriver
from selenium.common.exceptions import TimeoutException

from Pages.Login_Admin_page import Login_Admin_page
from utilities.read_properties import Read_Config
from pytest_metadata.plugin import metadata_key


# ----------------------------------------------------------
# PROJECT CONFIGURATION
# ----------------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent

SCREENSHOT_DIR = PROJECT_ROOT / "Reports" / "Screenshots"

pytest_plugins = ("reporting.pytest_plugin",)


# ----------------------------------------------------------
# BROWSER OPTIONS
# ----------------------------------------------------------

def pytest_addoption(parser):

    parser.addoption(
        "--my-browser",
        action="store",
        default="chrome",
        help="Browser selection: chrome, firefox, edge"
    )


@pytest.fixture(scope="session")
def browser_type(request):

    return request.config.getoption("--my-browser").lower()


# ----------------------------------------------------------
# DRIVER SETUP
# ----------------------------------------------------------

@pytest.fixture(scope="session")
def setup(browser_type):

    print("\n========== SETUP FIXTURE CALLED ==========")

    logging.info(f"Launching {browser_type} browser")

    driver = None

    try:

        if browser_type == "chrome":

            options = webdriver.ChromeOptions()

            if os.getenv("GITHUB_ACTIONS") == "true":

                options.add_argument("--headless=new")
                options.add_argument("--no-sandbox")
                options.add_argument("--disable-dev-shm-usage")
                options.add_argument("--window-size=1920,1080")

            else:

                options.add_argument("--start-maximized")

            driver = webdriver.Chrome(options=options)

        elif browser_type == "firefox":

            options = webdriver.FirefoxOptions()

            if os.getenv("GITHUB_ACTIONS") == "true":
                options.add_argument("-headless")

            driver = webdriver.Firefox(options=options)

        elif browser_type == "edge":

            options = webdriver.EdgeOptions()

            if os.getenv("GITHUB_ACTIONS") == "true":

                options.add_argument("--headless=new")
                options.add_argument("--no-sandbox")
                options.add_argument("--disable-dev-shm-usage")
                options.add_argument("--window-size=1920,1080")

            driver = webdriver.Edge(options=options)

        else:

            raise ValueError(
                f"Unsupported browser: {browser_type}"
            )

        driver.implicitly_wait(5)

        print("Browser Session ID:", driver.session_id)

        yield driver

    finally:

        if driver is not None:

            print("\n========== CLOSING BROWSER ==========")

            driver.quit()

            logging.info("Browser closed successfully")


# ----------------------------------------------------------
# ADMIN LOGIN FIXTURE
# ----------------------------------------------------------

@pytest.fixture(scope="session")
def login_setup(setup):

    driver = setup

    print("\n========== LOGIN FIXTURE CALLED ==========")
    print("Login Session ID:", driver.session_id)

    driver.set_page_load_timeout(40)

    admin_url = Read_Config.get_admin_page_url()

    try:

        driver.get(admin_url)

    except TimeoutException:

        logging.warning(
            "Page load timed out; checking whether page is usable"
        )

    login = Login_Admin_page(driver)

    login.wait_for_page_load()

    login.accept_cookies()

    username = Read_Config.get_username()
    password = Read_Config.get_password()

    login.login(username, password)

    logging.info("Admin login completed")

    return driver


# ----------------------------------------------------------
# PYTEST HTML REPORT METADATA
# ----------------------------------------------------------

def pytest_configure(config):

    config.stash[metadata_key]["Project"] = "TalentCentral+"

    config.stash[metadata_key]["Tester"] = "QA"

    config.stash[metadata_key]["Browser"] = (
        os.getenv("SELENIUM_BROWSER", "Chrome")
    )

    config.stash[metadata_key]["Framework"] = (
        "Selenium + Pytest + POM"
    )

    config.stash[metadata_key]["Report Type"] = (
        "Automation Execution"
    )


# ----------------------------------------------------------
# SCREENSHOT HELPER
# ----------------------------------------------------------

def safe_filename(name):

    return re.sub(r'[\\/*?:"<>|]', "_", name)


def capture_screenshot(driver, test_name, status):

    SCREENSHOT_DIR.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")

    screenshot_name = (
        f"{safe_filename(test_name)}_{status}_{timestamp}.png"
    )

    screenshot_path = SCREENSHOT_DIR / screenshot_name

    try:

        # Capture screenshot
        screenshot_bytes = driver.get_screenshot_as_png()

        # Save original PNG file
        with open(screenshot_path, "wb") as image_file:

            image_file.write(screenshot_bytes)

        logging.info(
            f"Screenshot saved: {screenshot_path}"
        )

        # Convert screenshot into Base64
        screenshot_base64 = base64.b64encode(
            screenshot_bytes
        ).decode("utf-8")

        return screenshot_base64

    except Exception as error:

        logging.error(
            f"Screenshot capture failed: {error}"
        )

        return None


# ----------------------------------------------------------
# PYTEST TEST EXECUTION HOOK
# ----------------------------------------------------------

@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):

    outcome = yield

    report = outcome.get_result()

    # Capture screenshot after test call phase
    if report.when == "call":

        driver = item.funcargs.get("login_setup")

        if driver is None:

            driver = item.funcargs.get("setup")

        if driver is not None:

            status = "PASSED" if report.passed else "FAILED"

            screenshot_base64 = capture_screenshot(
                driver,
                item.name,
                status
            )

            if screenshot_base64:

                try:

                    extra = list(
                        getattr(report, "extras", [])
                    )

                    # Embed screenshot directly into HTML report
                    extra.append(
                        pytest_html.extras.image(
                            screenshot_base64,
                            mime_type="image/png",
                            extension="png",
                            name=f"{status} Screenshot"
                        )
                    )

                    report.extras = extra

                    logging.info(
                        f"{status} screenshot attached to HTML report"
                    )

                except Exception as error:

                    logging.error(
                        f"HTML screenshot attachment failed: {error}"
                    )
