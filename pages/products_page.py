from __future__ import annotations

from pages.base_page import BasePage


class ProductsPage(BasePage):
    PATH = "/products"

    PAGE_TITLE = "h2.title"
    SEARCH_INPUT = "#search_product"
    SEARCH_BUTTON = "#submit_search"
    PRODUCT_CARDS = ".product-image-wrapper"
    ADD_TO_CART_BUTTONS = ".product-image-wrapper .productinfo .add-to-cart"
    MODAL_CONTINUE_SHOPPING = "button:has-text('Continue Shopping')"
    MODAL_VIEW_CART = ".modal-content a[href='/view_cart']"

    def load(self) -> "ProductsPage":
        self.goto(self.PATH)
        return self

    def search_product(self, name: str) -> "ProductsPage":
        self.fill(self.SEARCH_INPUT, name)
        self.click(self.SEARCH_BUTTON)
        self.wait_for_visible(self.PAGE_TITLE, has_text="Searched Products")
        return self

    def product_count(self) -> int:
        return self.count(self.PRODUCT_CARDS)

    def add_product_to_cart(self, index: int = 0) -> "ProductsPage":
        card = self.page.locator(self.PRODUCT_CARDS).nth(index)
        card.hover()
        card.locator(".productinfo .add-to-cart").click()
        self.wait_for_visible(self.MODAL_VIEW_CART)
        return self

    def continue_shopping(self) -> "ProductsPage":
        self.click(self.MODAL_CONTINUE_SHOPPING)
        return self

    def view_cart_from_modal(self):
        from pages.cart_page import CartPage

        self.click(self.MODAL_VIEW_CART)
        return CartPage(self.page)
