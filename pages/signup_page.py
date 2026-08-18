from __future__ import annotations

from pages.base_page import BasePage


class SignupPage(BasePage):
    """The 'Enter Account Information' form at /signup."""

    GENDER_MR = "#id_gender1"
    GENDER_MRS = "#id_gender2"
    PASSWORD = "#password"
    DAYS = "#days"
    MONTHS = "#months"
    YEARS = "#years"
    NEWSLETTER = "#newsletter"
    OPTIN = "#optin"
    FIRST_NAME = "#first_name"
    LAST_NAME = "#last_name"
    COMPANY = "#company"
    ADDRESS1 = "#address1"
    ADDRESS2 = "#address2"
    COUNTRY = "#country"
    STATE = "#state"
    CITY = "#city"
    ZIPCODE = "#zipcode"
    MOBILE_NUMBER = "#mobile_number"
    CREATE_ACCOUNT_BUTTON = "button[data-qa='create-account']"

    def fill_account_info(self, data: dict):
        from pages.account_created_page import AccountCreatedPage

        gender_selector = self.GENDER_MR if data.get("gender", "Mr") == "Mr" else self.GENDER_MRS
        self.check(gender_selector)
        self.fill(self.PASSWORD, data["password"])
        self.select_option(self.DAYS, data["day"])
        self.select_option(self.MONTHS, data["month"])
        self.select_option(self.YEARS, data["year"])
        self.fill(self.FIRST_NAME, data["first_name"])
        self.fill(self.LAST_NAME, data["last_name"])
        self.fill(self.ADDRESS1, data["address"])
        self.select_option(self.COUNTRY, data["country"])
        self.fill(self.STATE, data["state"])
        self.fill(self.CITY, data["city"])
        self.fill(self.ZIPCODE, data["zipcode"])
        self.fill(self.MOBILE_NUMBER, data["mobile_number"])
        self.click(self.CREATE_ACCOUNT_BUTTON)
        return AccountCreatedPage(self.page)
