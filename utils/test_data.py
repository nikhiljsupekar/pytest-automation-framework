from faker import Faker

fake = Faker()


def generate_user_data() -> dict:
    """Build a fresh, random user payload for signup/account-info forms."""
    unique_id = fake.unique.random_int(min=1000, max=999999)
    return {
        "name": fake.first_name(),
        "email": f"qa.automation.{unique_id}@example.com",
        "password": fake.password(length=10),
        "gender": "Mr",
        "day": "10",
        "month": "5",
        "year": "1995",
        "first_name": fake.first_name(),
        "last_name": fake.last_name(),
        "company": fake.company(),
        "address": fake.street_address(),
        "country": "United States",
        "state": fake.state(),
        "city": fake.city(),
        "zipcode": fake.postcode(),
        "mobile_number": fake.numerify("##########"),
    }
