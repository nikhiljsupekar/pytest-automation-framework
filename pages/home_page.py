from __future__ import annotations

from pages.base_page import BasePage


class HomePage(BasePage):
    PATH = "/"

    NAV_SIGNUP_LOGIN = "a[href='/login']"
    NAV_PRODUCTS = "a[href='/products']"
    NAV_CART = "a[href='/view_cart']"
    NAV_CONTACT_US = "a[href='/contact_us']"
    NAV_DELETE_ACCOUNT = "a[href='/delete_account']"
    NAV_LOGOUT = "a[href='/logout']"
    LOGGED_IN_AS = "li:has(a[href='/logout'])"
    ACCOUNT_DELETED_TEXT = "h2[data-qa='account-deleted']"

    def load(self) -> "HomePage":
        self.goto(self.PATH)
        return self

    def go_to_login(self):
        from pages.login_page import LoginPage

        self.click(self.NAV_SIGNUP_LOGIN)
        return LoginPage(self.page)

    def go_to_products(self):
        from pages.products_page import ProductsPage

        self.click(self.NAV_PRODUCTS)
        return ProductsPage(self.page)

    def go_to_cart(self):
        from pages.cart_page import CartPage

        self.click(self.NAV_CART)
        return CartPage(self.page)

    def go_to_contact_us(self):
        from pages.contact_us_page import ContactUsPage

        self.click(self.NAV_CONTACT_US)
        return ContactUsPage(self.page)

    def is_logged_in_as(self, username: str) -> bool:
        return self.page.get_by_text(f"Logged in as {username}").is_visible()

    def delete_account(self) -> bool:
        self.click(self.NAV_DELETE_ACCOUNT)
        return self.is_visible(self.ACCOUNT_DELETED_TEXT)
