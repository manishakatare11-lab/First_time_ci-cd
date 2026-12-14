import logging

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import (
    TimeoutException,
    NoSuchElementException
)

from base_page.base_page import BasePage


class Interviews(BasePage):

    def __init__(self, driver):
        self.driver = driver
        super().__init__(driver, "Locators/Interview/Interview.json")

    def fluent_wait(self, locator, timeout=15):
        return WebDriverWait(
            self.driver,
            timeout,
            poll_frequency=0.5,
            ignored_exceptions=[NoSuchElementException]
        ).until(EC.visibility_of_element_located(locator))

    def click_interview(self):

        try:
            # Check whether dropdown is already open
            self.fluent_wait(self.get_locator("Configure_and_schedule"), 3)
            logging.info("Interview dropdown is already open")

        except TimeoutException:
            logging.info("Interview dropdown is closed. Clicking Interview")

            self.do_click("Interviews")

            # Wait until dropdown becomes visible
            self.fluent_wait(self.get_locator("Configure_and_schedule"), 15)

    def config_schedule(self):
        self.click_interview()

        self.do_click("Configure_and_schedule")
        self.do_click("SIP")

        logging.info("Configure and Schedule opened successfully")