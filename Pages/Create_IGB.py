import logging
import random
import string
import time

from selenium.webdriver.common.by import By
from selenium.webdriver.support.wait import WebDriverWait
from base_page.base_page import BasePage
from selenium.webdriver.support import expected_conditions as EC

class CreateIGB(BasePage):

    def __init__(self, driver):
        self.driver = driver
        super().__init__(driver,"Locators/Create_IGB/Create_IGB.json")


    def manage_interview_guide(self):
       self.do_click("Manage_interview_guide")


    def add_guide_details(self):
        random_text = ''.join(random.choices(string.ascii_lowercase + string.digits, k=10))
        self.do_click("Create_interview_guide")
        self.do_send_keys("Interview_guide_name", random_text)

    def add_job_details(self, dropdown_name, index):

        self.do_click("Interview_Job_family")

        wait = WebDriverWait(self.driver, 15)

        wait.until(
            lambda driver: len([
                option for option in driver.find_elements(
                    By.XPATH, "//li[contains(@class,'li-items')]"
                )
                if option.is_displayed()
            ]) > index
        )

        options = [
            option for option in self.driver.find_elements(
                By.XPATH, "//li[contains(@class,'li-items')]"
            )
            if option.is_displayed()
        ]

        self.driver.execute_script(
            "arguments[0].scrollIntoView({block: 'center'});",
            options[index]
        )

        options[index].click()

    #def add_role_details(self, dropdown_name, index):
        #self.do_click("UserRole")
        #self.do_select_DD(dropdown_name, index)

    def add_role_details(self, dropdown_name, index):

        self.do_click("UserRole")
        wait = WebDriverWait(self.driver, 15)

        wait.until(
            lambda driver: len([
                option for option in driver.find_elements(
                    By.XPATH, "//li[@class='li-items ng-star-inserted']"
                )
                if option.is_displayed()
            ]) > index
        )

        options = [
            option for option in self.driver.find_elements(
                By.XPATH, "//li[@class='li-items ng-star-inserted']"
            )
            if option.is_displayed()
        ]

        self.driver.execute_script(
            "arguments[0].scrollIntoView({block: 'center'});",
            options[index]
        )

        options[index].click()

    def job_level_details(self, dropdown_name, index):
        wait = WebDriverWait(self.driver, 15)

        # Open Job Level dropdown
        self.do_click("JobLevel")

        # Wait for dropdown options
        option_locator = (
            By.XPATH,
            "//div[@role='listbox']//*[self::mat-option or self::div]"
            "[normalize-space()]"
        )

        wait.until(
            EC.visibility_of_any_elements_located(option_locator)
        )

        options = [
            option for option in self.driver.find_elements(*option_locator)
            if option.is_displayed() and option.text.strip()
        ]

        # Print available options
        print("Available Options:")
        for i, option in enumerate(options):
            print(i, option.text.strip())

        # Select option by index
        selected_option = options[index]

        print("Selected Job Level:", selected_option.text.strip())

        self.driver.execute_script(
            "arguments[0].scrollIntoView({block: 'center'});",
            selected_option
        )

        wait.until(
            EC.element_to_be_clickable(selected_option)
        )

        selected_option.click()

        time.sleep(5)
