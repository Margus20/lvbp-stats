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


def extraer_jugadores_pagina(driver, hr_idx):
    """Extrae todos los jugadores de la página actual."""
    table = driver.find_element(By.TAG_NAME, "table")
    rows = table.find_elements(By.TAG_NAME, "tr")[1:]
    
    jugadores = []
    for row in rows:
        cells = row.find_elements(By.TAG_NAME, "td")
        if len(cells) >= 9:
            nombre = cells[0].text.strip()
            equipo = cells[1].text.strip()
            hr = cells[hr_idx].text.strip()

            # Limpiar nombre (quitar posición pegada)
            for pos in ['RF', 'LF', 'CF', '1B', '2B', '3B', 'SS', 'C', 'DH', 'P']:
                if nombre.endswith(pos):
                    nombre = nombre[:-len(pos)].strip()

            # Saltar filas vacías o de resumen
            if nombre and hr and hr.isdigit() and len(nombre) > 3:
                jugadores.append({
                    'nombre': nombre,
                    'equipo': equipo,
                    'hr': int(hr)
                })
    
    return jugadores


def hay_siguiente_pagina(driver):
    """Verifica si hay botón 'Siguiente' disponible."""
    try:
        botones = driver.find_elements(By.CSS_SELECTOR, "a, button")
        for btn in botones:
            if 'siguiente' in btn.text.lower() or 'next' in btn.text.lower():
                return btn
    except:
        pass
    return None


def main():
    print("🚀 Bot simple v5 (con paginación)")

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

        # Clic en pestaña Bateo
        tabs = driver.find_elements(By.CSS_SELECTOR, "a, button, [role='tab'], .nav-link")
        for tab in tabs:
            if 'bateo' in tab.text.lower():
                clic_javascript(driver, tab)
                print(f"   ✅ Clic en: '{tab.text}'")
                break

        # Encontrar columna HR
        ths = driver.find_elements(By.TAG_NAME, "th")
        hr_idx = -1
        for i, th in enumerate(ths):
            if th.text.strip().upper() == 'HR':
                hr_idx = i
                break

        if hr_idx == -1:
            print("❌ No se encontró columna HR")
            return

        # Ordenar por HR (doble clic)
        print(f"🎯 Ordenando columna HR...")
        clic_javascript(driver, ths[hr_idx])
        time.sleep(1)
        clic_javascript(driver, ths[hr_idx])
        print(f"   ✅ Tabla ordenada")

        # 🆕 Navegar todas las páginas y extraer jugadores
        todos_jugadores = []
        pagina_actual = 1
        
        while True:
            print(f"\n📄 Extrayendo página {pagina_actual}...")
            jugadores_pagina = extraer_jugadores_pagina(driver, hr_idx)
            print(f"   ✅ {len(jugadores_pagina)} jugadores extraídos")
            todos_jugadores.extend(jugadores_pagina)

            # Buscar botón "Siguiente"
            btn_siguiente = hay_siguiente_pagina(driver)
            
            if btn_siguiente:
                # Verificar si el botón está habilitado (no desactivado)
                if 'disabled' not in btn_siguiente.get_attribute('class').lower():
                    print(f"   🔄 Yendo a página {pagina_actual + 1}...")
                    clic_javascript(driver, btn_siguiente)
                    pagina_actual += 1
                else:
                    print(f"   🏁 Última página alcanzada")
                    break
            else:
                print(f"   🏁 No hay más páginas")
                break

        print(f"\n📊 Total de jugadores extraídos: {len(todos_jugadores)}")

        # Ordenar por HR descendente
        todos_jugadores.sort(key=lambda x: x['hr'], reverse=True)

        print(f"\n🏆 Top 5 jonrones:")
        for i, j in enumerate(todos_jugadores[:5], 1):
            print(f"   #{i} {j['nombre']} ({j['equipo']}) - {j['hr']} HR")

        # Guardar
        contenido = f"// Test v5 - {time.strftime('%Y-%m-%d %H:%M:%S')}\nexport const TEST_LIDERES = {todos_jugadores[:5]};\n"
        
        url = f"https://api.github.com/repos/{REPO}/contents/{FILE}"
        headers = {"Authorization": f"token {TOKEN}"}
        resp = requests.get(url, headers=headers)
        sha = resp.json().get('sha') if resp.status_code == 200 else None
        
        data = {
            "message": "🤖 Test bot simple v5 (con paginación)",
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
