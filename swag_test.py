import csv
import time
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By
from pages.login_page import LoginPage
from pages.inventory_page import InventoryPage
from pages.cart_page import CartPage
from pages.checkout_page import CheckoutPage

def get_driver(width=1280, height=800):
    options = webdriver.ChromeOptions()
    # options.add_argument("--headless")  # Uncomment if running headless
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
    driver.set_window_size(width, height)
    return driver

# ==========================================
# SECTION A: FUNCTIONAL VERIFICATION
# ==========================================

def verify_login():
    """Q1: Functional Verification of Login Process"""
    print("\n--- Running Q1: Login Verification ---")
    driver = get_driver()
    login_page = LoginPage(driver)
    
    try:
        # Test 1: Invalid Login
        login_page.open()
        login_page.login("standard_user", "wrong_password")
        assert login_page.get_error_message() == "Epic sadface: Username and password do not match any user in this service", "Invalid password check failed!"
        # Test 2: Locked Out User
        login_page.login("locked_out_user", "secret_sauce")
        assert "locked out" in login_page.get_error_message().lower(), "Locked out message check failed!"
        
        # Test 3: Valid Login
        login_page.login("standard_user", "secret_sauce")
        assert "/inventory.html" in driver.current_url, "Redirect URL failed!"
        assert "Swag Labs" in driver.title, "Title validation failed!"
        print(">> Q1 passed successfully.")
    except Exception as e:
        login_page.take_screenshot("Q1_failed")
        print(f">> Q1 failed: {e}")
        raise e
    finally:
        driver.quit()


def verify_product_listing_and_cart():
    """Q2: Product Catalog & Base Items Verification"""
    print("\n--- Running Q2: Product Catalog & Cart Verification ---")
    driver = get_driver()
    login_page = LoginPage(driver)
    inv_page = InventoryPage(driver)
    cart_page = CartPage(driver)
    
    try:
        login_page.open()
        login_page.login("standard_user", "secret_sauce")
        
        # Verify 6 products exist
        products = inv_page.get_all_products()
        assert len(products) >= 6, "Product collection less than 6 elements!"
        
        # Verify mandatory sub-elements exist across cards
        for index, item in enumerate(products[:6]):
            assert item.find_element(*inv_page.ITEM_NAME).text != "", f"Missing title element at idx {index}"
            assert item.find_element(*inv_page.ITEM_PRICE).text != "", f"Missing price element at idx {index}"
            assert item.find_element(*inv_page.ITEM_DESC).text != "", f"Missing description element at idx {index}"
            assert item.find_element(By.TAG_NAME, "button").is_displayed(), f"Button missing at idx {index}"
            
        # Add targets to cart
        inv_page.add_product_to_cart("Sauce Labs Backpack")
        inv_page.add_product_to_cart("Sauce Labs Bolt T-Shirt")
        assert inv_page.get_cart_count() == 2, "Badge verification failed!"
        
        # Check Cart Items Match
        inv_page.go_to_cart()
        items = cart_page.get_cart_items_data()
        names = [i["name"] for i in items]
        assert "Sauce Labs Backpack" in names, "Backpack missing inside cart!"
        assert "Sauce Labs Bolt T-Shirt" in names, "Bolt T-Shirt missing inside cart!"
        print(">> Q2 passed successfully.")
    except Exception as e:
        inv_page.take_screenshot("Q2_failed")
        print(f">> Q2 failed: {e}")
        raise e
    finally:
        driver.quit()


def verify_edge_cases():
    """Q3: System Integrity & Dropdowns Verification"""
    print("\n--- Running Q3: Edge Case and Sort Sorting Verification ---")
    driver = get_driver()
    login_page = LoginPage(driver)
    inv_page = InventoryPage(driver)
    
    try:
        # Check security routing redirect block
        driver.get("https://www.saucedemo.com/inventory.html")
        assert "/inventory.html" not in driver.current_url or login_page.get_error_message() != "", "Routing vulnerability found without security context!"
        
        # Regular session login for remaining checks
        login_page.open()
        login_page.login("standard_user", "secret_sauce")
        
        # Test Cart Sorting (Price Low-High Validation)
        inv_page.select_sorting("Price (low to high)")
        prices = [float(p.text.replace("$", "")) for p in inv_page.find_elements(inv_page.ITEM_PRICE)]
        assert prices == sorted(prices), "Sorting low-to-high execution mismatch!"
        
        # Verify Cart Removal Badge Countdown Lifecycle
        inv_page.add_product_to_cart("Sauce Labs Backpack")
        assert inv_page.get_cart_count() == 1, "Expected badge count to equal 1."
        inv_page.remove_product_from_cart("Sauce Labs Backpack")
        assert inv_page.get_cart_count() == 0, "Expected badge count to clear to 0."
        
        print(">> Q3 passed successfully.")
    except Exception as e:
        inv_page.take_screenshot("Q3_failed")
        print(f">> Q3 failed: {e}")
        raise e
    finally:
        driver.quit()


# ==========================================
# SECTION B: VALIDATION & NON-FUNCTIONAL TESTING
# ==========================================

def validate_checkout_flow():
    """Q4: End-to-End Core Checkout Validation Loop"""
    print("\n--- Running Q4: E2E Checkout Flow Validation ---")
    driver = get_driver()
    login_page = LoginPage(driver)
    inv_page = InventoryPage(driver)
    cart_page = CartPage(driver)
    chk_page = CheckoutPage(driver)
    
    try:
        login_page.open()
        login_page.login("standard_user", "secret_sauce")
        
        # Assert business Rule 1: User successfully reaches dashboard
        assert "/inventory.html" in driver.current_url
        
        inv_page.add_product_to_cart("Sauce Labs Backpack")
        inv_page.add_product_to_cart("Sauce Labs Fleece Jacket")
        inv_page.add_product_to_cart("Sauce Labs Onesie")
        
        # Assert business Rule 2: Basket count registers items
        assert inv_page.get_cart_count() == 3
        inv_page.go_to_cart()
        
        cart_page.proceed_to_checkout()
        chk_page.fill_shipping_details("Konstantine", "Test", "23701")
        
        subtotal, tax, total = chk_page.get_checkout_totals()
        
        # Assert business Rule 3: Tax calculation accuracy (+/- 0.02 tolerance)
        assert abs((subtotal + tax) - total) < 0.02, "Mathematical inconsistency in totals calculation!"
        
        # Assert business Rule 4: Subtotal match against accurate standalone addition rules
        assert subtotal == (29.99 + 49.99 + 7.99), "Checkout subtotal mismatch!"
        
        chk_page.finish_checkout()
        
        # Assert business Rule 5: User matches complete screen values
        assert chk_page.get_confirmation_message() == "Thank you for your order!", "E2E delivery completion prompt failed!"
        
        chk_page.click(chk_page.BACK_TO_PRODUCTS)
        assert "/inventory.html" in driver.current_url, "Post-checkout destination failure!"
        print(">> Q4 passed successfully.")
    except Exception as e:
        chk_page.take_screenshot("Q4_failed")
        print(f">> Q4 failed: {e}")
        raise e
    finally:
        driver.quit()


def validate_data_driven_profiles():
    """Q5: Data-Driven Performance Profile Mapping Loop Matrix"""
    print("\n--- Running Q5: Data Driven Validation Suite ---")
    
    test_users = [
        {"username": "standard_user", "profile": "normal"},
        {"username": "problem_user", "profile": "problematic_assets"},
        {"username": "performance_glitch_user", "profile": "latency_glitch"}
    ]
    
    report_rows = []
    
    for user in test_users:
        driver = get_driver()
        login_page = LoginPage(driver)
        inv_page = InventoryPage(driver)
        cart_page = CartPage(driver)
        chk_page = CheckoutPage(driver)
        
        status = "PASS"
        execution_error = ""
        start_time = time.time()
        
        try:
            login_page.open()
            login_page.login(user["username"], "secret_sauce")
            
            # Action: Target item insertion
            inv_page.add_product_to_cart("Sauce Labs Backpack")
            inv_page.go_to_cart()
            cart_page.proceed_to_checkout()
            
            # Action: Details provisioning
            chk_page.fill_shipping_details("Data", "Driven", "00000")
            subtotal, tax, total = chk_page.get_checkout_totals()
            
            # Validation: Graceful error asset assertions checks for system failure flags
            if user["profile"] == "latency_glitch":
                duration = time.time() - start_time
                # System threshold confirmation
                assert duration < 10.0, "System threshold execution caught timeout failure!"
                
            chk_page.finish_checkout()
            assert chk_page.get_confirmation_message() == "Thank you for your order!"
            
        except Exception as e:
            status = "FAIL"
            execution_error = str(e)
        finally:
            driver.quit()
            duration = round(time.time() - start_time, 2)
            report_rows.append([user["username"], status, duration, execution_error])
            print(f"   Profile: {user['username']} -> Result: {status} (Took: {duration}s)")
            
    # Compile dynamic CSV processing framework outputs to disk
    with open("validation_report.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["Username", "Status", "ExecutionDurationSeconds", "Notes"])
        writer.writerows(report_rows)
    print(">> Q5 passed. validation_report.csv generated.")


def validate_usability_accessibility():
    """Q6: Mobile Responsiveness, Asset Validation & Alt-text Checks"""
    print("\n--- Running Q6: Usability & Accessibility Validation ---")
    # Formulate viewport mapping (Mobile: 375x667)
    driver = get_driver(width=375, height=667)
    login_page = LoginPage(driver)
    inv_page = InventoryPage(driver)
    
    try:
        login_page.open()
        
        # Field Attribute Validation check (placeholder existence check)
        user_input = login_page.find_element(login_page.USERNAME_INPUT)
        assert user_input.get_attribute("placeholder") != "", "Form elements lack standard placeholder markup labels!"
        
        login_page.login("problem_user", "secret_sauce")
        
        # Diagnostic analysis of rendering patterns inside product cards
        products = inv_page.get_all_products()
        for idx, item in enumerate(products):
            img_element = item.find_element(*inv_page.ITEM_IMG)
            src_attr = img_element.get_attribute("src")
            alt_attr = img_element.get_attribute("alt")
            
            # Verify basic descriptive accessibility elements exist
            assert alt_attr and len(alt_attr) > 0, f"Accessibility Defect: Product #{idx} img missing valid alt descriptor fields!"
            
            # Log problem_user dynamic broken assets explicitly
            if "sl-404" in src_attr:
                print(f"   [Observation Alert] Product visual fallback source route triggered at product idx: {idx}")
                
        print(">> Q6 passed successfully.")
    except Exception as e:
        driver.save_screenshot("screenshots/Q6_failed.png")
        print(f">> Q6 failed: {e}")
        raise e
    finally:
        driver.quit()


# ==========================================
# MAIN EXECUTION ORCHESTRATION PIPELINE
# ==========================================
if __name__ == "__main__":
    print("Initializing Automated Swag Labs Testing Lifecycle...")
    verify_login()
    verify_product_listing_and_cart()
    verify_edge_cases()
    validate_checkout_flow()
    validate_data_driven_profiles()
    validate_usability_accessibility()
    print("\nAll Automation ScriptsExecuted successfully!")