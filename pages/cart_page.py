from __future__ import annotations

from pages.base_page import BasePage


class CartPage(BasePage):
    PATH = "/view_cart"

    CART_ROWS = "#cart_info_table tbody tr"
    PROCEED_TO_CHECKOUT = "a:has-text('Proceed To Checkout')"

    def load(self) -> "CartPage":
        self.goto(self.PATH)
        return self

    def item_count(self) -> int:
        return self.count(self.CART_ROWS)

    def is_product_in_cart(self, product_name: str) -> bool:
        return self.page.locator(f"{self.CART_ROWS}:has-text('{product_name}')").count() > 0
