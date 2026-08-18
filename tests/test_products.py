import allure
import pytest


@allure.feature("Products & Cart")
@allure.severity(allure.severity_level.NORMAL)
@allure.title("Searching for a product returns matching results")
@pytest.mark.smoke
def test_search_product(home_page):
    products_page = home_page.go_to_products()

    products_page.search_product("Dress")

    assert products_page.is_visible(products_page.PAGE_TITLE)
    assert products_page.product_count() > 0


@allure.feature("Products & Cart")
@allure.severity(allure.severity_level.CRITICAL)
@allure.title("Adding a product updates the cart")
@pytest.mark.regression
def test_add_product_to_cart(home_page):
    products_page = home_page.go_to_products()

    products_page.add_product_to_cart(index=0)
    cart_page = products_page.view_cart_from_modal()

    assert cart_page.item_count() == 1
