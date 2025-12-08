import time
import uuid
import os
from datetime import datetime
import pytest
import requests
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options

# Frontend served by user's live server (configurable for CI)
FRONTEND_URL = os.environ.get("FRONTEND_URL", "http://127.0.0.1:5501")
# Backend API used for creating test users (configurable for CI)
API_URL = os.environ.get("API_URL", "http://localhost:5000")
# Remote Selenium endpoint (optional). Example: http://selenium:4444/wd/hub or http://localhost:4444/wd/hub
SELENIUM_REMOTE = os.environ.get("SELENIUM_REMOTE_URL", None)


@pytest.fixture(scope="session")
def driver():
    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--window-size=1920,1080")
    options.add_argument("--remote-allow-origins=*")

    # If a remote Selenium endpoint is provided (CI), use it. Otherwise use local Chrome.
    if SELENIUM_REMOTE:
        driver = webdriver.Remote(command_executor=SELENIUM_REMOTE, options=options)
    else:
        # Let Selenium/selenium-manager resolve the proper driver for the installed Chrome
        driver = webdriver.Chrome(options=options)

    yield driver
    driver.quit()


def unique_email(prefix="user"):
    return f"{prefix}+{uuid.uuid4().hex[:8]}@example.com"


def save_screenshot(driver, name: str):
    """Save screenshot into tests/screenshots with timestamp."""
    out_dir = os.path.join(os.path.dirname(__file__), "screenshots")
    os.makedirs(out_dir, exist_ok=True)
    ts = datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")
    path = os.path.join(out_dir, f"{ts}_{name}.png")
    driver.save_screenshot(path)
    return path


def test_index_navigate_customer(driver):
    driver.get(f"{FRONTEND_URL}/index.html")
    customer_btn = driver.find_element(By.XPATH, "//button[text()='Customer']")
    customer_btn.click()
    WebDriverWait(driver, 3).until(EC.url_contains("/login.html"))
    assert "/login.html" in driver.current_url


def test_index_navigate_manager(driver):
    driver.get(f"{FRONTEND_URL}/index.html")
    manager_btn = driver.find_element(By.XPATH, "//button[text()='Manager']")
    manager_btn.click()
    WebDriverWait(driver, 3).until(EC.url_contains("/login.html"))
    assert "/login.html" in driver.current_url


def test_register_and_login_customer_via_api(driver):
    email = unique_email('cust')
    payload = {
        "id": "C123",
        "name": "Test Customer",
        "email": email,
        "password": "pass123",
        "contactNo": "1112223333",
        "age": 30,
        "address": "123 Test St",
        "registrationNo": "REG123",
        "dob": "1990-01-01",
        "gender": "Other",
    }
    resp = requests.post(f"{API_URL}/customers", json=payload)
    assert resp.status_code == 201

    # Login via UI
    driver.execute_script("localStorage.setItem('role','customer')")
    driver.get(f"{FRONTEND_URL}/login.html")
    driver.find_element(By.ID, "email").send_keys(email)
    driver.find_element(By.ID, "password").send_keys("pass123")
    driver.find_element(By.XPATH, "//button[text()='Login']").click()
    WebDriverWait(driver, 5).until(EC.url_contains("/customer.html"))
    assert "/customer.html" in driver.current_url
    # save screenshot after successful customer login
    save_screenshot(driver, "customer_logged_in")


def test_register_and_login_manager_via_api(driver):
    email = unique_email('mgr')
    payload = {
        "id": "M123",
        "name": "Test Manager",
        "email": email,
        "password": "mgrpass",
        "contactNo": "9998887777",
        "department": "Operations",
    }
    resp = requests.post(f"{API_URL}/managers", json=payload)
    assert resp.status_code == 201

    # Login via UI
    driver.execute_script("localStorage.setItem('role','manager')")
    driver.get(f"{FRONTEND_URL}/login.html")
    driver.find_element(By.ID, "email").send_keys(email)
    driver.find_element(By.ID, "password").send_keys("mgrpass")
    driver.find_element(By.XPATH, "//button[text()='Login']").click()
    WebDriverWait(driver, 5).until(EC.url_contains("/manager.html"))
    assert "/manager.html" in driver.current_url
    # save screenshot after successful manager login
    save_screenshot(driver, "manager_logged_in")


def test_customer_page_has_expected_sections(driver):
    driver.execute_script("localStorage.setItem('role','customer')")
    driver.get(f"{FRONTEND_URL}/customer.html")
    WebDriverWait(driver, 5).until(EC.presence_of_element_located((By.ID, "dvdList")))
    WebDriverWait(driver, 5).until(EC.presence_of_element_located((By.ID, "rentalList")))
    assert driver.find_element(By.ID, "dvdList") is not None
    save_screenshot(driver, "customer_page_sections")


def test_manager_page_has_expected_sections(driver):
    driver.execute_script("localStorage.setItem('role','manager')")
    driver.get(f"{FRONTEND_URL}/manager.html")
    WebDriverWait(driver, 5).until(EC.presence_of_element_located((By.ID, "addDvdForm")))
    WebDriverWait(driver, 5).until(EC.presence_of_element_located((By.ID, "dvdList")))
    assert driver.find_element(By.ID, "addDvdForm") is not None
    save_screenshot(driver, "manager_page_sections")

