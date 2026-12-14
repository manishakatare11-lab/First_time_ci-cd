
import os
import time
from pathlib import Path

from openpyxl import Workbook, load_workbook
from selenium.webdriver import ActionChains, Keys

from selenium.webdriver.common.by import By
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import (
    TimeoutException,
    NoSuchElementException,
    StaleElementReferenceException
)

from utilities.jsonutil import read_json


class BasePage:

    def __init__(self, driver, json_path):

        self.driver = driver
        self.locators = read_json(json_path)

        self.wait = WebDriverWait(driver, 20)

        self.project_root = Path(__file__).resolve().parent.parent
        self.excel_file = self.project_root / "utilities" / "details.xlsx"

        print("Current Directory =", os.getcwd())
        print("Excel Path =", self.excel_file)

    # ---------------- DRIVER ----------------

    def get_driver(self):
        return self.driver

    # ---------------- LOCATORS ----------------

    def get_by(self, locator_type):

        locator_type = locator_type.lower()

        locator_map = {
            "id": By.ID,
            "name": By.NAME,
            "xpath": By.XPATH,
            "css": By.CSS_SELECTOR,
            "class": By.CLASS_NAME,
            "linktext": By.LINK_TEXT,
            "partiallinktext": By.PARTIAL_LINK_TEXT
        }

        if locator_type not in locator_map:
            raise Exception(f"Locator type not supported: {locator_type}")

        return locator_map[locator_type]

    def get_locator(self, element_name):

        element = self.locators.get(element_name)

        if element is None:
            raise Exception(
                f"Element '{element_name}' not found in JSON"
            )

        by = self.get_by(element["find_by"])
        value = element["identifier"]

        return by, value

    def get_element(self, element_name, timeout=20):

        locator = self.get_locator(element_name)

        return WebDriverWait(self.driver, timeout).until(
            EC.visibility_of_element_located(locator)
        )

    def get_elements(self, element_name, timeout=20):

        locator = self.get_locator(element_name)

        return WebDriverWait(self.driver, timeout).until(
            EC.presence_of_all_elements_located(locator)
        )

    # ---------------- CLICK ----------------

    def do_click(self, element_name, timeout=20):

        locator = self.get_locator(element_name)

        WebDriverWait(self.driver, timeout).until(
            EC.element_to_be_clickable(locator)
        ).click()

    # ---------------- SEND KEYS ----------------

    def do_send_keys(self, element_name, text, timeout=20):

        element = self.get_element(element_name, timeout)

        element.clear()
        element.send_keys(text)

    # ---------------- GET TEXT ----------------

    def get_text(self, element_name):

        return self.get_element(element_name).text

    # ---------------- DRIVER WAITS ----------------

    def wait_for_page_load(self, timeout=30):

        WebDriverWait(self.driver, timeout).until(
            lambda driver:
            driver.execute_script("return document.readyState") == "complete"
        )

    def wait_for_element(self, element_name, timeout=20):

        return self.get_element(element_name, timeout)

    def wait_for_clickable(self, element_name, timeout=20):

        locator = self.get_locator(element_name)

        return WebDriverWait(self.driver, timeout).until(
            EC.element_to_be_clickable(locator)
        )

    # ---------------- DROPDOWN ----------------

    def do_select_DD(self, dropdown_name, index, timeout=20):

        self.do_click(dropdown_name, timeout)

        option_locator = (By.XPATH, "//li[contains(@class,'li-items')]")

        def get_visible_options(driver):

            return [
                option for option in driver.find_elements(*option_locator)
                if option.is_displayed()
            ]

        WebDriverWait(self.driver, timeout).until(
            lambda driver: len(get_visible_options(driver)) > index
        )

        options = get_visible_options(self.driver)

        self.driver.execute_script(
            "arguments[0].scrollIntoView({block: 'center'});",
            options[index]
        )

        options[index].click()

    # ---------------- SCROLL ----------------
    def scroll(self, direction="down", pixels=500):

        if direction == "down":
            self.driver.execute_script(
                "window.scrollBy(0, arguments[0]);", pixels
            )

        elif direction == "up":
            self.driver.execute_script(
                "window.scrollBy(0, -arguments[0]);", pixels
            )

        elif direction == "bottom":
            self.driver.execute_script(
                "window.scrollTo(0, document.body.scrollHeight);"
            )

        elif direction == "top":
            self.driver.execute_script(
                "window.scrollTo(0, 0);"
            )

    # ---------------- VISIBILITY ----------------

    def is_element_visible(self, element_name, timeout=5):

        try:
            self.get_element(element_name, timeout)
            return True

        except (TimeoutException, NoSuchElementException):
            return False

    # ---------------- COOKIES ----------------

    def accept_cookies(self):

        try:
            button = WebDriverWait(self.driver, 10).until(
                EC.element_to_be_clickable(
                    (
                        By.XPATH,
                        "//*[self::button or self::a]"
                        "[normalize-space(.)='OK']"
                    )
                )
            )

            button.click()
            print("Cookies accepted")

        except TimeoutException:
            print("Cookie popup not found")

    # ---------------- EXCEL SAVE ----------------

    def Save_details(
        self,
        candidate_name,
        candidate_email,
        common_login_url
    ):

        file_path = self.excel_file

        file_path.parent.mkdir(parents=True, exist_ok=True)

        try:

            if file_path.exists():
                workbook = load_workbook(file_path)
                sheet = workbook.active

            else:
                workbook = Workbook()
                sheet = workbook.active
                sheet.title = "Interview Details"

            if sheet.max_row == 1 and sheet["A1"].value is None:

                sheet.append([
                    "Candidate Name",
                    "Candidate Email",
                    "Common Login URL"
                ])

            sheet.append([
                candidate_name,
                candidate_email,
                common_login_url
            ])

            workbook.save(file_path)
            workbook.close()

            print("Excel saved successfully:", file_path)

        except Exception as e:

            print(
                f"Excel save failed: {type(e).__name__}: {e}"
            )
            raise

    # ---------------- EXCEL READ ----------------

    def read_excel(self):

        file_path = self.excel_file

        if not file_path.exists():
            print("Excel file not found:", file_path)
            return []

        workbook = load_workbook(file_path, read_only=True)

        try:

            sheet = workbook.active

            data = []

            for row in sheet.iter_rows(
                min_row=2,
                max_col=3,
                values_only=True
            ):

                candidate_name, candidate_email, common_login_url = row

                data.append((
                    candidate_name,
                    candidate_email,
                    common_login_url
                ))

            return data

        finally:
            workbook.close()
