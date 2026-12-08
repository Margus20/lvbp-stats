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

def main():
    print("🚀 Bot simple iniciado")
    
    options = Options()
    options.add_argument("--headless")
    options.add_argument("--no-sandbox")
    driver = webdriver.Chrome(options=options)
    
    try:
        driver.get("https://stats.lvbp.com/lideres.php")
        WebDriverWait(driver, 10).until(EC.presence_of_element_located((By.TAG_NAME, "table")))
        time.sleep(2)
        
        # Hacer clic en la pestaña Bateo
        tabs = driver.find_elements(By.CSS_SELECTOR, "a, button, [role='tab']")
        for tab in tabs:
            if 'bateo' in tab.text.lower():
                tab.click()
                time.sleep(2)
                break
        
        # Hacer clic en la columna HR para ordenar
        ths = driver.find_elements(By.TAG_NAME, "th")
        for th in ths:
            if 'HR' in th.text:
                th.click()
                time.sleep(2)
                th.click()  # Segundo clic para orden descendente
                time.sleep(2)
                break
        
        # Extraer datos
        table = driver.find_element(By.TAG_NAME, "table")
        rows = table.find_elements(By.TAG_NAME, "tr")[1:]  # Saltar encabezado
        
        jugadores = []
        for row in rows[:35]:  # Tomar primeras 35 filas
            cells = row.find_elements(By.TAG_NAME, "td")
            if len(cells) >= 9:
                nombre = cells[0].text.strip()
                equipo = cells[1].text.strip()
                hr = cells[8].text.strip()
                
                # Limpiar nombre (quitar posición)
                for pos in ['RF', 'LF', 'CF', '1B', '2B', '3B', 'SS', 'C', 'DH', 'P']:
                    nombre = nombre.replace(pos, '').strip()
                
                # Saltar filas vacías o de resumen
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
            "message": "🤖 Test bot simple",
            "content": base64.b64encode(contenido.encode()).decode(),
        }
        if sha:
            data["sha"] = sha
        
        resp = requests.put(url, headers=headers, json=data)
        print(f"\n✅ Archivo subido: {resp.status_code}")
        
    except Exception as e:
        print(f"❌ Error: {e}")
    finally:
        driver.quit()

if __name__ == '__main__':
    main()
