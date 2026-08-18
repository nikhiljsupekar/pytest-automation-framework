from __future__ import annotations

from pages.base_page import BasePage


class ContactUsPage(BasePage):
    PATH = "/contact_us"

    NAME = "input[data-qa='name']"
    EMAIL = "input[data-qa='email']"
    SUBJECT = "input[data-qa='subject']"
    MESSAGE = "textarea[data-qa='message']"
    UPLOAD_FILE = "input[name='upload_file']"
    SUBMIT_BUTTON = "input[data-qa='submit-button']"
    SUCCESS_MESSAGE = "div.status.alert-success"
    HOME_BUTTON = "a[data-qa='home-button']"

    def load(self) -> "ContactUsPage":
        self.goto(self.PATH)
        return self

    def submit_form(self, name: str, email: str, subject: str, message: str, file_path: str | None = None):
        self.fill(self.NAME, name)
        self.fill(self.EMAIL, email)
        self.fill(self.SUBJECT, subject)
        self.fill(self.MESSAGE, message)
        if file_path:
            self.page.locator(self.UPLOAD_FILE).set_input_files(file_path)
        self.page.once("dialog", lambda dialog: dialog.accept())
        self.click(self.SUBMIT_BUTTON)
        self.wait_for_visible(self.SUCCESS_MESSAGE)
        return self

    def get_success_message(self) -> str:
        return self.get_text(self.SUCCESS_MESSAGE)

    def click_home(self):
        from pages.home_page import HomePage

        self.click(self.HOME_BUTTON)
        return HomePage(self.page)
