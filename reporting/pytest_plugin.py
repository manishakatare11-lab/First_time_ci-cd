
from pathlib import Path
import re
import logging
import pytest
from pytest_html import extras


PROJECT_ROOT = Path(__file__).resolve().parents[1]

SCREENSHOT_DIR = PROJECT_ROOT / "Reports" / "Screenshots"


def safe_name(value):
    return re.sub(
        r"[^A-Za-z0-9_.-]+",
        "_",
        value
    )[:150]


def find_driver(item):

    # Find an already-created Selenium WebDriver
    for value in item.funcargs.values():

        if callable(getattr(value, "save_screenshot", None)):
            return value

    return None


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):

    outcome = yield
    report = outcome.get_result()

    if report.failed:

        report.extras = list(
            getattr(report, "extras", []) or []
        )

        driver = find_driver(item)

        if driver is not None:

            SCREENSHOT_DIR.mkdir(
                parents=True,
                exist_ok=True
            )

            screenshot_path = (
                SCREENSHOT_DIR /
                f"{safe_name(item.nodeid)}_{report.when}.png"
            )

            try:

                success = driver.save_screenshot(
                    str(screenshot_path)
                )

                if success and screenshot_path.exists():

                    with open(screenshot_path, "rb") as image_file:

                        import base64

                        image_data = base64.b64encode(
                            image_file.read()
                        ).decode("utf-8")

                    report.extras.append(
                        extras.png(
                            image_data,
                            name=f"Failure Screenshot - {report.when}"
                        )
                    )

            except Exception:

                logging.exception(
                    "Screenshot capture failed: %s",
                    item.nodeid
                )

        error_details = str(report.longrepr) if report.longrepr else "No traceback available."

        report.extras.append(
            extras.text(
                error_details[-12000:],
                name=f"Failure Details - {report.when}"
            )
        )
