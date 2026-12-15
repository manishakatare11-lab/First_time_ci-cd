
import logging

import pytest

from Pages.Login_Admin_page import Login_Admin_page
from utilities.read_properties import Read_Config
from utilities.customer_logger import Log_Maker


class Test_01_Admin_login:

    def setup_method(self):
        self.admin_page_url = Read_Config.get_admin_page_url()
        self.username = Read_Config.get_username()
        self.password = Read_Config.get_password()
        #self.invalid_password = Read_Config.get_invalid_login()
        self.logger = Log_Maker.log_gen()

    def test_valid_admin_login(self, login_setup):
        self.driver = login_setup

        login = Login_Admin_page(self.driver)

        assert login.get_dashboard_text() == "TalentCentral+"

        self.logger.info("Logged in Successfully")

        self.driver.save_screenshot(
            "../Screenshots/screenshot1.png"
        )

    @pytest.mark.skip(reason="Temporarily skipping this test")
    def test_invalid_admin_login(self, setup):
        self.driver = setup
        self.driver.get(self.admin_page_url)

        login = Login_Admin_page(self.driver)
        login.accept_cookies()
        login.login(self.username, self.invalid_password)

        assert login.get_error_text() == "Enter a valid username and password combination to sign in"

        self.logger.info("Invalid login credentials verified")
