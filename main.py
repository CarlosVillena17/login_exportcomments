from fastapi import FastAPI, HTTPException
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.service import Service
from google.cloud import storage
import os
import json
import time

app = FastAPI()

EXPORTCOMMENTS_EMAIL = os.getenv("EXPORTCOMMENTS_EMAIL", "contact@deepfeel-labs.com")
EXPORTCOMMENTS_PASSWORD = os.getenv("EXPORTCOMMENTS_PASSWORD", "734323dasdgdfgas##432")
CREDENTIALS_BUCKET_NAME = os.getenv("CREDENTIALS_BUCKET_NAME")  # opcional

def configurar_driver():
    chrome_options = Options()
    #chrome_options.add_argument("--headless=new")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--window-size=1920,1080")


    chrome_options.add_argument("--disable-blink-features=AutomationControlled")
    chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
    chrome_options.add_experimental_option("useAutomationExtension", False)


    #chrome_options.binary_location = "/usr/bin/chromium"

    #service = Service("/usr/bin/chromedriver")
    driver = webdriver.Chrome(options=chrome_options)
    return driver


def login_and_get_tokens():
    driver = configurar_driver()
    wait = WebDriverWait(driver, 15)

    try:
        driver.get("https://exportcomments.com/login")
        time.sleep(15)

        email_input = wait.until(
            EC.visibility_of_element_located((
                By.CSS_SELECTOR,
                "form[role='form'] input[placeholder='Email']"
            ))
        )
        email_input.click()
        email_input.send_keys(Keys.CONTROL, "a")
        email_input.send_keys(Keys.DELETE)
        email_input.send_keys(EXPORTCOMMENTS_EMAIL)

        time.sleep(2)

        password_input = wait.until(
            EC.visibility_of_element_located((
                By.CSS_SELECTOR,
                "form[role='form'] input[placeholder='Password']"
            ))
        )
        password_input.click()
        password_input.send_keys(Keys.CONTROL, "a")
        password_input.send_keys(Keys.DELETE)
        password_input.send_keys(EXPORTCOMMENTS_PASSWORD)

        time.sleep(2)

        login_btn = wait.until(
            EC.element_to_be_clickable((
                By.XPATH,
                "//form[@role='form']//button[contains(text(),'Login')]"
            ))
        )
        login_btn.click()

        time.sleep(5)

        cookies = driver.get_cookies()

        jwt_token = None
        refresh_token = None

        for c in cookies:
            name = c.get("name")
            value = c.get("value")
            if name == "jwt_token":
                jwt_token = value
            if name == "jwt_refresh_token":
                refresh_token = value

        if not jwt_token or not refresh_token:
            raise RuntimeError("No se encontraron jwt_token o jwt_refresh_token en las cookies")

        data = {
            "url": "https://app.exportcomments.com",
            "cookies": cookies
        }

        credenciales_json = json.dumps(data, ensure_ascii=False, indent=4)
        return jwt_token, refresh_token, credenciales_json

    finally:
        driver.quit()


def upload_credentials_to_gcs(content: str, filename: str = "credenciales.json"):
    if not CREDENTIALS_BUCKET_NAME:
        print("CREDENTIALS_BUCKET_NAME no configurado, no se sube a GCS.")
        return

    client = storage.Client()
    bucket = client.bucket(CREDENTIALS_BUCKET_NAME)
    blob = bucket.blob(filename)
    blob.upload_from_string(content, content_type="application/json")
    print(f"gs://{CREDENTIALS_BUCKET_NAME}/{filename}")


@app.get("/tokens")
def get_tokens():
    try:
        jwt_token, refresh_token, credenciales_json = login_and_get_tokens()

        # Si quieres subir el JSON al bucket, descomenta:
        # upload_credentials_to_gcs(credenciales_json)

        return {
            "jwt_token": jwt_token,
            "jwt_refresh_token": refresh_token
        }

    except Exception as e:
        print("Error:", e)
        raise HTTPException(status_code=500, detail=str(e))
