import base64

import pytest
import logging
import os
from datetime import datetime

import pytest_html
from pytest_html import extras
from selenium import webdriver
from selenium.common.exceptions import TimeoutException

from Pages.Login_Admin_page import Login_Admin_page
from utilities.read_properties import Read_Config
from pytest_metadata.plugin import metadata_key


def pytest_addoption(parser):
    parser.addoption(
        "--my-browser",
        action="store",
        default="chrome",
        help="Browser selection: chrome, firefox, edge"
    )

pytest_plugins = ("reporting.pytest_plugin",)

@pytest.fixture(scope="session")
def browser_type(request):
    return request.config.getoption("--my-browser").lower()


@pytest.fixture(scope="session")
def setup(browser_type):

    print("\n========== SETUP FIXTURE CALLED ==========")

    logging.info(f"Launching {browser_type} browser")

    if browser_type == "chrome":
        driver = webdriver.Chrome()

    elif browser_type == "firefox":
        driver = webdriver.Firefox()

    elif browser_type == "edge":
        driver = webdriver.Edge()

    else:
        raise ValueError(
            f"Unsupported browser: {browser_type}"
        )

    driver.maximize_window()
    driver.implicitly_wait(5)

    print("Browser Session ID:", driver.session_id)

    yield driver

    print("\n========== CLOSING BROWSER ==========")

    driver.quit()


@pytest.fixture(scope="session")
def login_setup(setup):

    driver = setup

    print("\n========== LOGIN FIXTURE CALLED ==========")
    print("Login Session ID:", driver.session_id)

    driver.set_page_load_timeout(40)

    try:
        driver.get(Read_Config.get_admin_page_url())

    except TimeoutException:
        logging.warning(
            "Page load timed out; checking whether page is usable"
        )

    login = Login_Admin_page(driver)

    login.wait_for_page_load()
    login.accept_cookies()

    login.login(
        Read_Config.get_username(),
        Read_Config.get_password()
    )

    logging.info("Admin login completed")

    return driver
###---
def pytest_configure(config):

    config.stash[metadata_key]["Project"] = "TalentCentral+"
    config.stash[metadata_key]["Tester"] = "QA"
    config.stash[metadata_key]["Browser"] = "Chrome"
    config.stash[metadata_key]["Framework"] = "Selenium + Pytest + POM"
    config.stash[metadata_key]["Report Type"] = "Automation Execution"


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()

    if report.when == "call":

        driver = item.funcargs.get("login_setup")

        if driver:
            os.makedirs("Screenshots", exist_ok=True)

            status = "PASSED" if report.passed else "FAILED"

            screenshot_name = (
                f"{item.name}_{status}_"
                f"{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
            )

            screenshot_path = os.path.abspath(
                os.path.join("Screenshots", screenshot_name)
            )

            # Take screenshot
            driver.save_screenshot(screenshot_path)

            # Convert screenshot to Base64
            with open(screenshot_path, "rb") as image_file:
                image_data = base64.b64encode(
                    image_file.read()
                ).decode("utf-8")

            # Attach screenshot to HTML report
            extra = getattr(report, "extras", [])

            extra.append(
                pytest_html.extras.png(
                    image_data,
                    name=f"{status} Screenshot"
                )
            )

            report.extras = extra
