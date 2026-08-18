from __future__ import annotations

from playwright.sync_api import Page

from config.config import BASE_URL, DEFAULT_TIMEOUT_MS


class BasePage:
    """Common Playwright actions shared by every page object."""

    def __init__(self, page: Page):
        self.page = page
        self.base_url = BASE_URL
        self.page.set_default_timeout(DEFAULT_TIMEOUT_MS)

    def goto(self, path: str = "/") -> None:
        url = path if path.startswith("http") else f"{self.base_url}{path}"
        self.page.goto(url)

    def click(self, selector: str) -> None:
        self.page.locator(selector).first.click()
        # If the click triggered a navigation, make sure the destination page's own
        # scripts (e.g. form-submit handlers bound on document ready) have attached
        # before the caller starts interacting with it. A no-op when already loaded.
        self.page.wait_for_load_state("load")

    def fill(self, selector: str, text: str) -> None:
        self.page.locator(selector).first.fill(text)

    def select_option(self, selector: str, value: str) -> None:
        self.page.locator(selector).first.select_option(value)

    def check(self, selector: str) -> None:
        locator = self.page.locator(selector).first
        if not locator.is_checked():
            locator.check()

    def get_text(self, selector: str) -> str:
        return self.page.locator(selector).first.inner_text()

    def is_visible(self, selector: str) -> bool:
        return self.page.locator(selector).first.is_visible()

    def wait_for_visible(self, selector: str, *, has_text: str | None = None, timeout: int | None = None) -> None:
        locator = self.page.locator(selector, has_text=has_text) if has_text else self.page.locator(selector)
        locator.first.wait_for(state="visible", timeout=timeout)

    def count(self, selector: str) -> int:
        return self.page.locator(selector).count()

    def title(self) -> str:
        return self.page.title()

    def current_url(self) -> str:
        return self.page.url
