from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select
from pages.base_page import BasePage

class InventoryPage(BasePage):
    INVENTORY_ITEMS = (By.CLASS_NAME, "inventory_item")
    ITEM_NAME = (By.CLASS_NAME, "inventory_item_name")
    ITEM_PRICE = (By.CLASS_NAME, "inventory_item_price")
    ITEM_DESC = (By.CLASS_NAME, "inventory_item_desc")
    ITEM_IMG = (By.CSS_SELECTOR, ".inventory_item_img img")
    SORT_DROPDOWN = (By.CLASS_NAME, "product_sort_container")
    CART_BADGE = (By.CLASS_NAME, "shopping_cart_badge")
    CART_LINK = (By.CLASS_NAME, "shopping_cart_link")

    def get_all_products(self):
        return self.find_elements(self.INVENTORY_ITEMS)

    def add_product_to_cart(self, product_name):
        # Locate the product card dynamically based on text layout
        xpath_btn = f"//div[text()='{product_name}']/ancestor::div[@class='inventory_item_description']//button"
        self.click((By.XPATH, xpath_btn))

    def remove_product_from_cart(self, product_name):
        xpath_btn = f"//div[text()='{product_name}']/ancestor::div[@class='inventory_item_description']//button"
        self.click((By.XPATH, xpath_btn))

    def get_cart_count(self):
        try:
            return int(self.get_text(self.CART_BADGE))
        except Exception:
            return 0

    def select_sorting(self, option_text):
        dropdown = Select(self.find_element(self.SORT_DROPDOWN))
        dropdown.select_by_visible_text(option_text)

    def go_to_cart(self):
        self.click(self.CART_LINK)