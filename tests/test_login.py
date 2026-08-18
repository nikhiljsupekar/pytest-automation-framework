import allure
import pytest

from pages.login_page import LoginPage


@allure.feature("Login")
@allure.severity(allure.severity_level.NORMAL)
@allure.title("Invalid credentials show an error message")
@pytest.mark.smoke
def test_login_with_invalid_credentials(home_page):
    login_page = home_page.go_to_login()

    login_page.login("not_a_real_user_9999@example.com", "wrong-password")

    assert "incorrect" in login_page.get_login_error().lower()


@allure.feature("Login")
@allure.severity(allure.severity_level.MINOR)
@allure.title("Login page renders both the login and signup forms")
@pytest.mark.smoke
def test_login_page_loads_directly(page):
    login_page = LoginPage(page).load()

    assert login_page.is_visible(login_page.LOGIN_BUTTON)
    assert login_page.is_visible(login_page.SIGNUP_BUTTON)
