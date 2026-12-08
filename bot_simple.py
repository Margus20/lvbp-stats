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


def cerrar_banners(driver):
    """Intenta cerrar cualquier banner de cookies o modal que bloquee la página."""
    try:
        posibles_textos = ['aceptar', 'accept', 'acepto', 'permitir todas', 'de acuerdo']
        botones = driver.find_elements(By.CSS_SELECTOR, "button, a, span, div[role='button']")
        for btn in botones:
            try:
                texto = btn.text.lower()
                if any(t in texto for t in posibles_textos) and len(texto) < 30:
                    driver.execute_script("arguments[0].click();", btn)
                    print(f"   🧹 Cerrado banner: '{btn.text}'")
                    time.sleep(1)
                    break
            except:
                continue
    except Exception as e:
        print(f"   (sin banners que cerrar: {e})")


def clic_javascript(driver, elemento):
    """Hace clic usando JavaScript, ignorando overlays."""
    driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", elemento)
    time.sleep(0.5)
    driver.execute_script("arguments[0].click();", elemento)
    time.sleep(2)


def main():
    print("🚀 Bot simple iniciado")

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

        # 🆕 Cerrar banners de cookies si existen
        print("🧹 Buscando banners para cerrar...")
        cerrar_banners(driver)

        # 🆕 Hacer clic en la pestaña Bateo con JavaScript
        print("🏏 Buscando pestaña Bateo...")
        tabs = driver.find_elements(By.CSS_SELECTOR, "a, button, [role='tab'], .nav-link")
        for tab in tabs:
            if 'bateo' in tab.text.lower():
                clic_javascript(driver, tab)
                print(f"   ✅ Clic en: '{tab.text}'")
                break

        # 🆕 Hacer clic en la columna HR con JavaScript (doble clic para orden descendente)
        print("🎯 Buscando columna HR...")
        ths = driver.find_elements(By.TAG_NAME, "th")
        for th in ths:
            if th.text.strip().upper() == 'HR':
                clic_javascript(driver, th)
                print(f"   ✅ Primer clic en HR")
                time.sleep(1)
                clic_javascript(driver, th)
                print(f"   ✅ Segundo clic en HR (orden descendente)")
                break

        # Extraer datos
        print("📥 Extrayendo filas...")
        table = driver.find_element(By.TAG_NAME, "table")
        rows = table.find_elements(By.TAG_NAME, "tr")[1:]

        jugadores = []
        for row in rows[:40]:
            cells = row.find_elements(By.TAG_NAME, "td")
            if len(cells) >= 9:
                nombre = cells[0].text.strip()
                equipo = cells[1].text.strip()
                hr = cells[8].text.strip()

                # Limpiar nombre (quitar posición pegada)
                for pos in ['RF', 'LF', 'CF', '1B', '2B', '3B', 'SS', 'C', 'DH', 'P']:
                    if nombre.endswith(pos):
                        nombre = nombre[:-len(pos)].strip()

                # Saltar filas vacías o de resumen de equipo
                if nombre and hr and hr.isdigit() and len(nombre) > 3:
                    jugadores.append({
                        'nombre': nombre,
                        'equipo': equipo,
                        'hr': int(hr)
                    })

        # Ordenar por HR descendente
        jugadores.sort(key=lambda x: x['hr'], reverse=True)

        print(f"\n📊 Top 5 jonrones:")
        for i, j in enumerate(jugadores[:5], 1):
            print(f"   #{i} {j['nombre']} ({j['equipo']}) - {j['hr']} HR")

        # Guardar en archivo de prueba
        contenido = f"// Test - {time.strftime('%Y-%m-%d %H:%M:%S')}\nexport const TEST_LIDERES = {jugadores[:5]};\n"

        # Subir a GitHub
        url = f"https://api.github.com/repos/{REPO}/contents/{FILE}"
        headers = {"Authorization": f"token {TOKEN}"}

        resp = requests.get(url, headers=headers)
        sha = resp.json().get('sha') if resp.status_code == 200 else None

        data = {
            "message": "🤖 Test bot simple v2",
            "content": base64.b64encode(contenido.encode()).decode(),
        }
        if sha:
            data["sha"] = sha

        resp = requests.put(url, headers=headers, json=data)
        print(f"\n✅ Archivo subido: {resp.status_code}")

    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        driver.quit()


if __name__ == '__main__':
    main()
