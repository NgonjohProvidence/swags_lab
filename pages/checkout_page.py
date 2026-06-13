from selenium.webdriver.common.by import By
from pages.base_page import BasePage

class CheckoutPage(BasePage):
    FIRST_NAME = (By.ID, "first-name")
    LAST_NAME = (By.ID, "last-name")
    POSTAL_CODE = (By.ID, "postal-code")
    CONTINUE_BUTTON = (By.ID, "continue")
    
    SUBTOTAL_LABEL = (By.CLASS_NAME, "summary_subtotal_label")
    TAX_LABEL = (By.CLASS_NAME, "summary_tax_label")
    TOTAL_LABEL = (By.CLASS_NAME, "summary_total_label")
    FINISH_BUTTON = (By.ID, "finish")
    
    COMPLETE_HEADER = (By.CLASS_NAME, "complete-header")
    BACK_TO_PRODUCTS = (By.ID, "back-to-products")

    def fill_shipping_details(self, first, last, zipcode):
        self.send_keys(self.FIRST_NAME, first)
        self.send_keys(self.LAST_NAME, last)
        self.send_keys(self.POSTAL_CODE, zipcode)
        self.click(self.CONTINUE_BUTTON)

    def get_checkout_totals(self):
        # Extract and parse numeric floats out of text statements like: "Item total: $29.99"
        subtotal = float(self.get_text(self.SUBTOTAL_LABEL).split("$")[1])
        tax = float(self.get_text(self.TAX_LABEL).split("$")[1])
        total = float(self.get_text(self.TOTAL_LABEL).split("$")[1])
        return subtotal, tax, total

    def finish_checkout(self):
        self.click(self.FINISH_BUTTON)

    def get_confirmation_message(self):
        return self.get_text(self.COMPLETE_HEADER)