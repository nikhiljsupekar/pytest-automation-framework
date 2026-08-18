import pytest

from utils.test_data import generate_user_data


@pytest.mark.regression
def test_user_can_register_and_delete_account(home_page):
    user = generate_user_data()

    login_page = home_page.go_to_login()
    signup_page = login_page.signup(user["name"], user["email"])

    account_created_page = signup_page.fill_account_info(user)
    assert account_created_page.is_account_created()

    home = account_created_page.click_continue()
    assert home.is_logged_in_as(user["name"])

    assert home.delete_account()
