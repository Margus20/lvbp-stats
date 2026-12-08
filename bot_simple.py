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


def verificar_ordenamiento(driver, columna_idx, ascendente=False):
    """
    Verifica si la tabla está ordenada correctamente.
    Retorna True si el primer valor es el mayor (o menor si ascendente=True).
    """
    table = driver.find_element(By.TAG_NAME, "table")
    rows = table.find_elements(By.TAG_NAME, "tr")[1:]
    
    if len(rows) < 2:
        return False
    
    valores = []
    for row in rows[:10]:
        cells = row.find_elements(By.TAG_NAME, "td")
        if len(cells) > columna_idx:
            val = cells[columna_idx].text.strip()
            try:
                valores.append(float(val.replace(',', '.')))
            except:
                pass
    
    if len(valores) < 2:
        return False
    
    if ascendente:
        # Para efectividad: el primero debe ser el menor
        return valores[0] <= min(valores[1:5])
    else:
        # Para HR: el primero debe ser el mayor
        return valores[0] >= max(valores[1:5])


def main():
    print("🚀 Bot simple v4 (con verificación)")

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

        # Hacer clic hasta que se ordene (máximo 3 intentos)
        print(f"🎯 Ordenando columna HR (índice {hr_idx})...")
        for intento in range(1, 4):
            clic_javascript(driver, ths[hr_idx])
            print(f"   Intento {intento}: clic en HR")
            
            if verificar_ordenamiento(driver, hr_idx, ascendente=False):
                print(f"   ✅ Tabla ordenada correctamente")
                break
            else:
                print(f"   ⚠️ Tabla no ordenada, reintentando...")
                time.sleep(1)

        # Extraer datos
        table = driver.find_element(By.TAG_NAME, "table")
        rows = table.find_elements(By.TAG_NAME, "tr")[1:]
        print(f"\n🔎 Total de filas: {len(rows)}")

        jugadores = []
        for row in rows[:35]:
            cells = row.find_elements(By.TAG_NAME, "td")
            if len(cells) >= 9:
                nombre = cells[0].text.strip()
                equipo = cells[1].text.strip()
                hr = cells[hr_idx].text.strip()

                # Limpiar nombre
                for pos in ['RF', 'LF', 'CF', '1B', '2B', '3B', 'SS', 'C', 'DH', 'P']:
                    if nombre.endswith(pos):
                        nombre = nombre[:-len(pos)].strip()

                if nombre and hr and hr.isdigit() and len(nombre) > 3:
                    jugadores.append({
                        'nombre': nombre,
                        'equipo': equipo,
                        'hr': int(hr)
                    })

        jugadores.sort(key=lambda x: x['hr'], reverse=True)

        print(f"\n📊 Top 5 jonrones:")
        for i, j in enumerate(jugadores[:5], 1):
            print(f"   #{i} {j['nombre']} ({j['equipo']}) - {j['hr']} HR")

        # Guardar
        contenido = f"// Test v4 - {time.strftime('%Y-%m-%d %H:%M:%S')}\nexport const TEST_LIDERES = {jugadores[:5]};\n"
        
        url = f"https://api.github.com/repos/{REPO}/contents/{FILE}"
        headers = {"Authorization": f"token {TOKEN}"}
        resp = requests.get(url, headers=headers)
        sha = resp.json().get('sha') if resp.status_code == 200 else None
        
        data = {
            "message": "🤖 Test bot simple v4",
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
