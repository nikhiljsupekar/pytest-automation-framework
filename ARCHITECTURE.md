# Architecture

## Overview

This is a **Page Object Model (POM)** test automation framework: Python + Playwright (sync API) +
pytest, targeting [automationexercise.com](https://www.automationexercise.com). The goal of POM is
separation of concerns — tests describe *what* a user does; page objects know *how* to do it on the
actual DOM. When the site's markup changes, one page object file changes; every test that uses it
keeps working unmodified.

## Layered architecture

```mermaid
flowchart TB
    subgraph Runner["Test Runner"]
        PT["pytest"]
        PW["pytest-playwright plugin<br/>(provides page/browser/context fixtures,<br/>--headed / --slowmo / --browser flags)"]
    end

    subgraph TestLayer["tests/ — WHAT to verify"]
        CT["conftest.py<br/>(home_page fixture, screenshot-on-failure hook)"]
        T1["test_login.py"]
        T2["test_signup.py"]
        T3["test_products.py"]
        T4["test_contact_us.py"]
    end

    subgraph PageLayer["pages/ — HOW to drive the UI"]
        BP["BasePage<br/>(click, fill, wait_for_visible, ...)"]
        HP["HomePage"]
        LP["LoginPage"]
        SP["SignupPage"]
        ACP["AccountCreatedPage"]
        PP["ProductsPage"]
        CP["CartPage"]
        CUP["ContactUsPage"]
    end

    subgraph Support["Support"]
        CFG["config/config.py<br/>(BASE_URL, timeouts)"]
        UT["utils/test_data.py<br/>(Faker random user data)"]
    end

    Site[("automationexercise.com")]

    PT --> PW --> CT
    CT --> T1 & T2 & T3 & T4
    T1 & T2 & T3 & T4 --> HP
    HP --> LP --> SP --> ACP
    HP --> PP --> CP
    HP --> CUP
    HP & LP & SP & ACP & PP & CP & CUP --> BP
    BP --> CFG
    T2 --> UT
    BP -->|Playwright driver| Site
```

**Dependency rule:** arrows only point downward/inward. Tests depend on page objects; page objects
depend on `BasePage` and `config`; nothing in `pages/` or `config/` ever imports from `tests/`. This
is what makes page objects reusable across any number of test files.

## Folder structure

```
Playwright_Python/
├── config/
│   ├── __init__.py
│   └── config.py              # BASE_URL, DEFAULT_TIMEOUT_MS — env-overridable
├── pages/                     # One class per logical page/screen
│   ├── base_page.py           # Shared Playwright actions every page object inherits
│   ├── home_page.py
│   ├── login_page.py
│   ├── signup_page.py         # "Enter Account Information" form
│   ├── account_created_page.py
│   ├── products_page.py
│   ├── cart_page.py
│   └── contact_us_page.py
├── tests/
│   ├── conftest.py            # Shared fixtures + pytest hooks (see INTERVIEW_GUIDE.md)
│   ├── test_login.py
│   ├── test_signup.py
│   ├── test_products.py
│   └── test_contact_us.py
├── utils/
│   └── test_data.py           # Faker-based random user/data generator
├── pytest.ini                 # pytest + pytest-playwright configuration
├── requirements.txt
└── README.md
```

## Why a class per page (not per test)

Each page object exposes only two kinds of members:

- **Locators** — class constants (CSS selectors), grouped at the top, preferring the site's
  `data-qa="…"` attributes because they're stable and were put there specifically for automation
  (as opposed to CSS classes used for styling, which change more often).
- **Actions** — methods named after user intent (`login()`, `signup()`, `add_product_to_cart()`),
  never after implementation detail (`clickButton3()`).

A method that navigates returns the **next page object**, which is what makes test code read as a
fluent chain instead of a flat script:

```python
login_page = home_page.go_to_login()
signup_page = login_page.signup(user["name"], user["email"])
account_created_page = signup_page.fill_account_info(user)
home_page = account_created_page.click_continue()
```

This chain is also a form of compile-time-ish safety: `LoginPage` doesn't have an
`add_product_to_cart()` method, so calling the wrong action on the wrong page fails fast and
obviously, right where the mistake was made.

See [INTERVIEW_GUIDE.md](INTERVIEW_GUIDE.md) for the execution walkthrough, `conftest.py` deep
dive, real debugging case studies from building this, and an interview Q&A cheat sheet.
