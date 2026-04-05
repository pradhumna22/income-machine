# tools/pod_uploader.py
import os
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from dotenv import load_dotenv

load_dotenv()

def _headless_driver():
    opts = Options()
    opts.add_argument("--headless")
    opts.add_argument("--no-sandbox")
    opts.add_argument("--disable-dev-shm-usage")
    opts.add_argument("--disable-gpu")
    return webdriver.Chrome(options=opts)

class PODUploader:
    def upload_redbubble(self, image_path: str, title: str,
                          description: str, tags: list[str]) -> bool:
        """Uploads one design to Redbubble via browser automation."""
        driver = _headless_driver()
        wait = WebDriverWait(driver, 20)
        try:
            driver.get("https://www.redbubble.com/auth/login")
            wait.until(EC.presence_of_element_located((By.ID, "email"))).send_keys(
                os.getenv("REDBUBBLE_EMAIL", ""))
            driver.find_element(By.ID, "password").send_keys(
                os.getenv("REDBUBBLE_PASSWORD", ""))
            driver.find_element(By.CSS_SELECTOR, "[type='submit']").click()
            time.sleep(3)
            driver.get("https://www.redbubble.com/portfolio/images/new")
            wait.until(EC.presence_of_element_located(
                (By.CSS_SELECTOR, "input[type='file']")
            )).send_keys(os.path.abspath(image_path))
            time.sleep(5)
            title_el = wait.until(EC.presence_of_element_located(
                (By.CSS_SELECTOR, "input[name='title']")))
            title_el.clear()
            title_el.send_keys(title[:60])
            desc_el = driver.find_element(By.CSS_SELECTOR, "textarea[name='description']")
            desc_el.clear()
            desc_el.send_keys(description[:500])
            tags_el = driver.find_element(By.CSS_SELECTOR, "input[name='tags']")
            tags_el.send_keys(", ".join(tags[:10]))
            driver.find_element(By.CSS_SELECTOR, "[type='submit']").click()
            time.sleep(5)
            return True
        except Exception as e:
            print(f"Redbubble upload error: {e}")
            return False
        finally:
            driver.quit()

    def upload_teepublic(self, image_path: str, title: str,
                          tags: list[str]) -> bool:
        """Uploads one design to Teepublic via browser automation."""
        driver = _headless_driver()
        wait = WebDriverWait(driver, 20)
        try:
            driver.get("https://www.teepublic.com/user/sign_in")
            wait.until(EC.presence_of_element_located(
                (By.ID, "user_email"))).send_keys(os.getenv("TEEPUBLIC_EMAIL", ""))
            driver.find_element(By.ID, "user_password").send_keys(
                os.getenv("TEEPUBLIC_PASSWORD", ""))
            driver.find_element(By.CSS_SELECTOR, "[type='submit']").click()
            time.sleep(3)
            driver.get("https://www.teepublic.com/designs/new")
            wait.until(EC.presence_of_element_located(
                (By.CSS_SELECTOR, "input[type='file']")
            )).send_keys(os.path.abspath(image_path))
            time.sleep(5)
            driver.find_element(By.ID, "design_title").send_keys(title[:80])
            driver.find_element(By.ID, "design_tag_list").send_keys(
                ", ".join(tags[:5]))
            driver.find_element(By.CSS_SELECTOR, "[type='submit']").click()
            time.sleep(5)
            return True
        except Exception as e:
            print(f"Teepublic upload error: {e}")
            return False
        finally:
            driver.quit()
