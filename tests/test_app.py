import os
import time
import uuid

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By

BASE_URL = os.environ.get("BASE_URL", "http://app:5000")


def make_driver():
    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    return webdriver.Chrome(options=options)


def test_home_page_loads():
    driver = make_driver()
    try:
        driver.get(BASE_URL)
        assert "DevOps Notes App" in driver.title
        heading = driver.find_element(By.TAG_NAME, "h1").text
        assert heading == "DevOps Notes App"
        status = driver.find_element(By.ID, "status").text
        assert "connected to the database" in status
    finally:
        driver.quit()


def test_add_note_is_saved_in_database():
    note_text = f"Selenium note {uuid.uuid4().hex[:8]}"
    driver = make_driver()
    try:
        driver.get(BASE_URL)
        driver.find_element(By.ID, "note-input").send_keys(note_text)
        driver.find_element(By.ID, "add-note").click()
        time.sleep(2)
        notes = [item.text for item in driver.find_elements(By.CLASS_NAME, "note")]
        assert note_text in notes
    finally:
        driver.quit()
