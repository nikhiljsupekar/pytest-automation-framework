from __future__ import annotations

import os

import pytest

from pages.home_page import HomePage

SCREENSHOTS_DIR = "screenshots"


@pytest.fixture
def home_page(page) -> HomePage:
    return HomePage(page).load()


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()

    if report.when == "call" and report.failed:
        page = item.funcargs.get("page")
        if page is not None:
            os.makedirs(SCREENSHOTS_DIR, exist_ok=True)
            safe_name = item.name.replace("[", "_").replace("]", "_")
            page.screenshot(path=os.path.join(SCREENSHOTS_DIR, f"{safe_name}.png"))
