import pytest


@pytest.mark.smoke
def test_search_product(home_page):
    products_page = home_page.go_to_products()

    products_page.search_product("Dress")

    assert products_page.is_visible(products_page.PAGE_TITLE)
    assert products_page.product_count() > 0


@pytest.mark.regression
def test_add_product_to_cart(home_page):
    products_page = home_page.go_to_products()

    products_page.add_product_to_cart(index=0)
    cart_page = products_page.view_cart_from_modal()

    assert cart_page.item_count() == 1
