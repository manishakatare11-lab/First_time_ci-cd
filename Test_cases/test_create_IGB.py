
import logging
import pytest

from Pages.Create_IGB import CreateIGB
from Pages.interview import Interviews


@pytest.mark.usefixtures("login_setup")
class TestCreateIGB:

    @pytest.fixture(scope="class", autouse=True)
    def initialize_pages(self, login_setup, request):

        driver = login_setup

        request.cls.driver = driver
        request.cls.interview = Interviews(driver)
        request.cls.createigb = CreateIGB(driver)

    @pytest.mark.order(1)
    def test_01_click_interview(self):

        logging.info("Test 1: Click on Interview section")

        self.interview.click_interview()
        self.interview.wait_for_page_load()

        logging.info("Interview section opened successfully")

    @pytest.mark.order(2)
    def test_02_manage_interview_guide(self):

        logging.info("Test 2: Manage Interview Guide")

        self.createigb.manage_interview_guide()

        logging.info("Manage Interview Guide opened successfully")

    @pytest.mark.order(3)
    def test_03_add_guide_details(self):

        logging.info("Test 3: Add Interview Guide details")

        self.createigb.add_guide_details()

        logging.info("Interview Guide details added successfully")

    @pytest.mark.order(4)
    def test_04_select_job_family(self):

        logging.info("Test 4: Select Job Family")

        self.createigb.add_job_details("jobType", 2)

        logging.info("Job Family selected successfully")

    @pytest.mark.order(5)
    def test_05_select_role_type(self):
        logging.info("Test 5: Select Role Type")
        self.createigb.add_role_details("RoleType", 0)
        logging.info("Role Type selected successfully")

    @pytest.mark.order(6)
    def test_06_select_job_level(self):
        logging.info("Test 6: Select Job Title")
        self.createigb.job_level_details("JobLevel_item", 0)
        logging.info("Job Level selected successfully")
