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


def main():
    print("🚀 Bot simple v6 (con límite de páginas)")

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

        # 🆕 Navegar páginas con LÍMITE de 5 páginas máximo
        todos_jugadores = []
        nombres_vistos = set()  # Para detectar duplicados
        pagina_actual = 1
        MAX_PAGINAS = 5  # Límite de seguridad
        
        while pagina_actual <= MAX_PAGINAS:
            print(f"\n📄 Extrayendo página {pagina_actual}...")
            jugadores_pagina = extraer_jugadores_pagina(driver, hr_idx)
            print(f"   ✅ {len(jugadores_pagina)} jugadores extraídos")
            
            # Filtrar duplicados
            nuevos = 0
            for j in jugadores_pagina:
                if j['nombre'] not in nombres_vistos:
                    todos_jugadores.append(j)
                    nombres_vistos.add(j['nombre'])
                    nuevos += 1
            
            print(f"   🆕 {nuevos} jugadores nuevos (total acumulado: {len(todos_jugadores)})")
            
            # Si no hay jugadores nuevos, detenerse
            if nuevos == 0:
                print(f"   🏁 No hay más jugadores nuevos, deteniendo")
                break
            
            # Buscar botón "Siguiente" en la paginación
            # 🆕 Buscar específicamente en el contenedor de paginación
            try:
                paginacion = driver.find_element(By.CSS_SELECTOR, ".pagination, .pager, [class*='pagin']")
                botones = paginacion.find_elements(By.TAG_NAME, "a")
                btn_siguiente = None
                for btn in botones:
                    texto = btn.text.strip().lower()
                    if 'siguiente' in texto or 'next' in texto or '»' in texto:
                        btn_siguiente = btn
                        break
                
                if btn_siguiente:
                    print(f"   🔄 Yendo a página {pagina_actual + 1}...")
                    clic_javascript(driver, btn_siguiente)
                    pagina_actual += 1
                else:
                    print(f"   🏁 No hay botón siguiente")
                    break
            except Exception as e:
                print(f"   🏁 No se encontró paginación: {e}")
                break

        print(f"\n📊 Total de jugadores únicos extraídos: {len(todos_jugadores)}")

        # Ordenar por HR descendente
        todos_jugadores.sort(key=lambda x: x['hr'], reverse=True)

        print(f"\n🏆 Top 5 jonrones:")
        for i, j in enumerate(todos_jugadores[:5], 1):
            print(f"   #{i} {j['nombre']} ({j['equipo']}) - {j['hr']} HR")

        # Guardar
        contenido = f"// Test v6 - {time.strftime('%Y-%m-%d %H:%M:%S')}\nexport const TEST_LIDERES = {todos_jugadores[:5]};\n"
        
        url = f"https://api.github.com/repos/{REPO}/contents/{FILE}"
        headers = {"Authorization": f"token {TOKEN}"}
        resp = requests.get(url, headers=headers)
        sha = resp.json().get('sha') if resp.status_code == 200 else None
        
        data = {
            "message": "🤖 Test bot simple v6 (con límite de páginas)",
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
