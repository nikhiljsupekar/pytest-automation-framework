from __future__ import annotations

from pages.base_page import BasePage


class AccountCreatedPage(BasePage):
    ACCOUNT_CREATED_TEXT = "h2[data-qa='account-created']"
    CONTINUE_BUTTON = "a[data-qa='continue-button']"

    def is_account_created(self) -> bool:
        return self.is_visible(self.ACCOUNT_CREATED_TEXT)

    def click_continue(self):
        from pages.home_page import HomePage

        self.click(self.CONTINUE_BUTTON)
        return HomePage(self.page)
