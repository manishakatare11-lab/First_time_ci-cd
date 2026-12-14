import time

from Pages.interview import Interviews


class Test_Interviews:

    def test_click_interview_page(self, login_setup):
        driver = login_setup
        interview = Interviews(driver)
        interview.click_interview()
        interview.config_schedule()
        interview.wait_for_page_load()
        time.sleep(5)
        print("click interview")

       # assert contact.get_name_text() == "Contact"

