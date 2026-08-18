# Playwright Python POM Framework — automationexercise.com

A Page Object Model test automation framework built with **Playwright** and **pytest**,
targeting [https://www.automationexercise.com](https://www.automationexercise.com).

## Project structure

```
Playwright_Python/
├── config/
│   └── config.py            # BASE_URL, timeouts (overridable via env vars)
├── pages/
│   ├── base_page.py         # Shared Playwright actions (click, fill, etc.)
│   ├── home_page.py
│   ├── login_page.py
│   ├── signup_page.py       # "Enter Account Information" form
│   ├── account_created_page.py
│   ├── products_page.py
│   ├── cart_page.py
│   └── contact_us_page.py
├── tests/
│   ├── conftest.py          # `home_page` fixture + screenshot-on-failure hook
│   ├── test_login.py
│   ├── test_signup.py
│   ├── test_products.py
│   └── test_contact_us.py
├── utils/
│   └── test_data.py         # Faker-based random test data generator
├── pytest.ini
└── requirements.txt
```

## Setup

```powershell
# 1. Create and activate a virtual environment
python -m venv venv
.\venv\Scripts\Activate.ps1

# 2. Install dependencies
pip install -r requirements.txt

# 3. Install Playwright browser binaries
playwright install
```

## Running tests

```powershell
# Run the full suite (headless Chromium by default)
pytest

# Run a specific file
pytest tests/test_login.py

# Run only smoke tests
pytest -m smoke

# Run headed, with a slower pace for debugging
pytest --headed --slowmo 500

# Run on a different browser
pytest --browser firefox
```

An HTML report is generated at `reports/report.html` after each run.
Screenshots for failed tests are saved to `screenshots/`.

## Design notes

- **BasePage** centralizes common Playwright interactions so page objects stay declarative
  (locators + business methods only).
- Each page object method that navigates returns the **next page object**, so tests read as a
  fluent chain: `home_page.go_to_login().signup(...).fill_account_info(...)`.
- Locators favor automationexercise.com's `data-qa` attributes where available, since they're
  stable and intended for test automation.
- Test data is randomized per run via `Faker` (`utils/test_data.py`) so signup tests don't
  collide on "email already exists".
- `pytest.ini` sets `pythonpath = .` so `pages`, `utils`, and `config` are importable from tests
  without installing the project as a package.

## Extending the framework

- Add new page objects under `pages/`, subclassing `BasePage`.
- Add new locators as class constants; add behavior as instance methods.
- Add fixtures (e.g. a `logged_in_home_page` fixture) to `tests/conftest.py` to reduce
  duplication across tests that need an authenticated session.
