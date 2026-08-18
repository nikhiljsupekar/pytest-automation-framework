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

### Allure report (optional but recommended)

`allure-pytest` (Python side) is already in `requirements.txt`. To *view* the interactive report
you also need the Allure commandline tool, which is a separate Java-based CLI, not a pip package:

```powershell
# Requires Java (JRE 8+) already installed
npm install -g allure-commandline
allure --version   # sanity check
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

A self-contained `pytest-html` report is generated at `reports/report.html` after each run.
Screenshots for failed tests are saved to `screenshots/` and also attached directly to the
matching test in the Allure report.

## Allure report

Every `pytest` run already writes raw Allure results to `reports/allure-results/` (wired up via
`--alluredir` in `pytest.ini`). Turn those into the interactive report:

```powershell
# Build a static HTML report and open it
allure generate reports/allure-results -o reports/allure-report --clean
allure open reports/allure-report

# Or skip the static build and serve results directly (opens a browser automatically)
allure serve reports/allure-results
```

What you get, beyond pytest-html:
- **Steps** — every `BasePage` action (`click`, `fill`, `select_option`, `wait_for_visible`, ...)
  is decorated with `@allure.step`, so each test expands into a readable, timed action log —
  useful for seeing exactly which step a failure happened on without reading the traceback.
- **Features/severity** — each test carries `@allure.feature("...")` and
  `@allure.severity(...)`, so the report's "Behaviors" view groups tests by page
  (Login / Signup / Products & Cart / Contact Us) rather than by file.
- **Failure screenshots** — the `conftest.py` hook that saves a screenshot on failure also
  attaches it (plus the failing page's URL) directly onto that test's page in the report.
- **Trend/History** — if you keep `reports/allure-report/history/` around between runs
  (`allure generate` picks it up automatically from the previous `allure-report/history` folder,
  so copy it forward, or point CI at a persistent results dir), the Overview page's "Trend" chart
  starts showing pass/fail history across runs instead of "nothing to show."

`reports/` is gitignored, so results/report directories are regenerated locally or in CI — they're
never committed.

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
