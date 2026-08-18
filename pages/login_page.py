from __future__ import annotations

from pages.base_page import BasePage


class LoginPage(BasePage):
    PATH = "/login"

    LOGIN_EMAIL = "input[data-qa='login-email']"
    LOGIN_PASSWORD = "input[data-qa='login-password']"
    LOGIN_BUTTON = "button[data-qa='login-button']"
    LOGIN_ERROR = "text=Your email or password is incorrect!"

    SIGNUP_NAME = "input[data-qa='signup-name']"
    SIGNUP_EMAIL = "input[data-qa='signup-email']"
    SIGNUP_BUTTON = "button[data-qa='signup-button']"
    SIGNUP_ERROR = "text=Email Address already exist!"

    def load(self) -> "LoginPage":
        self.goto(self.PATH)
        return self

    def login(self, email: str, password: str):
        from pages.home_page import HomePage

        self.fill(self.LOGIN_EMAIL, email)
        self.fill(self.LOGIN_PASSWORD, password)
        self.click(self.LOGIN_BUTTON)
        return HomePage(self.page)

    def signup(self, name: str, email: str):
        from pages.signup_page import SignupPage

        self.fill(self.SIGNUP_NAME, name)
        self.fill(self.SIGNUP_EMAIL, email)
        self.click(self.SIGNUP_BUTTON)
        return SignupPage(self.page)

    def get_login_error(self) -> str:
        return self.get_text(self.LOGIN_ERROR)

    def get_signup_error(self) -> str:
        return self.get_text(self.SIGNUP_ERROR)
