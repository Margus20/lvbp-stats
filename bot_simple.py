import os
import requests
import base64
import time
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

TOKEN = os.environ.get('GITHUB_TOKEN')
REPO = 'Margus20/lvbp-stats'
FILE = 'js/datos/lideres_test.js'


def clic_javascript(driver, elemento):
    driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", elemento)
    time.sleep(0.5)
    driver.execute_script("arguments[0].click();", elemento)
    time.sleep(2)


def main():
    print("🚀 Bot simple v3 (diagnóstico)")

    options = Options()
    options.add_argument("--headless")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--window-size=1920,1080")
    driver = webdriver.Chrome(options=options)

    try:
        driver.get("https://stats.lvbp.com/lideres.php")
        WebDriverWait(driver, 15).until(EC.presence_of_element_located((By.TAG_NAME, "table")))
        time.sleep(2)

        tabs = driver.find_elements(By.CSS_SELECTOR, "a, button, [role='tab'], .nav-link")
        for tab in tabs:
            if 'bateo' in tab.text.lower():
                clic_javascript(driver, tab)
                print(f"   ✅ Clic en: '{tab.text}'")
                break

        ths = driver.find_elements(By.TAG_NAME, "th")
        for th in ths:
            if th.text.strip().upper() == 'HR':
                clic_javascript(driver, th)
                time.sleep(1)
                clic_javascript(driver, th)
                print(f"   ✅ Doble clic en HR")
                break

        table = driver.find_element(By.TAG_NAME, "table")
        rows = table.find_elements(By.TAG_NAME, "tr")[1:]
        print(f"\n🔎 Total de filas en la tabla: {len(rows)}")

        print("\n🔎 FILAS CRUDAS (nombre | HR):")
        for i, row in enumerate(rows[:20]):
            cells = row.find_elements(By.TAG_NAME, "td")
            if len(cells) >= 9:
                nombre = cells[0].text.strip()
                hr = cells[8].text.strip()
                print(f"   FILA {i+1}: [{nombre}] | [{hr}]")

    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        driver.quit()


if __name__ == '__main__':
    main()
