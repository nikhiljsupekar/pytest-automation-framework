import allure
import pytest

from faker import Faker

fake = Faker()


@allure.feature("Contact Us")
@allure.severity(allure.severity_level.NORMAL)
@allure.title("Submitting the contact form shows a success message")
@pytest.mark.smoke
def test_submit_contact_us_form(home_page):
    contact_page = home_page.go_to_contact_us()

    contact_page.submit_form(
        name=fake.name(),
        email=fake.email(),
        subject="Automated test inquiry",
        message="This message was submitted by an automated Playwright test.",
    )

    assert "Success" in contact_page.get_success_message()
