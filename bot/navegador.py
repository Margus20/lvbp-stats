# ==========================================
# NAVEGADOR: abrir Chrome y hacer clics
# ==========================================
import time
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
from .helpers import normalizar


def iniciar_driver():
    """Abre Chrome en modo headless y devuelve el driver."""
    options = Options()
    options.add_argument("--headless")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-gpu")
    options.add_argument("--window-size=1920,1080")
    driver = webdriver.Chrome(options=options)
    print("🌐 Chrome iniciado")
    return driver


def cerrar_driver(driver):
    """Cierra el navegador de forma segura."""
    try:
        driver.quit()
        print("🌐 Chrome cerrado")
    except Exception as e:
        print(f"   (aviso al cerrar: {e})")


def abrir_pagina(driver, url):
    """Navega a la URL y espera a que cargue la tabla."""
    print(f"📡 Conectando a {url}...")
    driver.get(url)
    WebDriverWait(driver, 15).until(
        EC.presence_of_element_located((By.TAG_NAME, "table"))
    )
    time.sleep(2)
    cerrar_banners(driver)


def cerrar_banners(driver):
    """
    Intenta cerrar cualquier banner de cookies o modal
    que bloquee los clics (causa del error 'click intercepted').
    """
    try:
        posibles = ['aceptar', 'accept', 'acepto', 'permitir', 'de acuerdo', 'ok']
        botones = driver.find_elements(By.CSS_SELECTOR, "button, a, span, div[role='button']")
        for btn in botones:
            try:
                texto = btn.text.lower().strip()
                if texto and len(texto) < 30 and any(p in texto for p in posibles):
                    driver.execute_script("arguments[0].click();", btn)
                    print(f"   🧹 Cerrado banner: '{btn.text}'")
                    time.sleep(1)
                    return True
            except Exception:
                continue
    except Exception:
        pass
    return False


def clic_javascript(driver, elemento):
    """
    Hace clic usando JavaScript, ignorando overlays invisibles.
    Esto evita el error 'element click intercepted'.
    """
    driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", elemento)
    time.sleep(0.5)
    driver.execute_script("arguments[0].click();", elemento)
    time.sleep(2)


def hacer_clic_en_pestana(driver, nombre_pestana):
    """Busca y hace clic en una pestaña (Bateo, Pitcheo, etc.)."""
    print(f"🔍 Buscando pestaña '{nombre_pestana}'...")
    tabs = driver.find_elements(By.CSS_SELECTOR, "a, button, [role='tab'], .nav-link")
    for tab in tabs:
        if nombre_pestana.lower() in tab.text.lower():
            clic_javascript(driver, tab)
            print(f"   ✅ Clic en: '{tab.text}'")
            return True
    print(f"   ⚠️ No se encontró '{nombre_pestana}'")
    return False


def cambiar_a_pitcheo(driver):
    """Busca el dropdown de categorías y selecciona Pitcheo."""
    print("🔄 Buscando dropdown para cambiar a Pitcheo...")
    selects = driver.find_elements(By.TAG_NAME, "select")
    for select_elem in selects:
        options = select_elem.find_elements(By.TAG_NAME, "option")
        for option in options:
            if 'pitcheo' in option.text.lower() or 'pitching' in option.text.lower():
                Select(select_elem).select_by_visible_text(option.text)
                time.sleep(3)
                print("   ✅ Dropdown cambiado a Pitcheo")
                return True
    print("   ⚠️ No se encontró el dropdown de Pitcheo")
    return False


def buscar_th_por_abreviatura(driver, abreviatura):
    """
    Busca el <th> cuyo texto coincida con la abreviatura.
    Devuelve (elemento_th, indice) o (None, -1) si no lo encuentra.
    """
    # Scroll horizontal para ver todas las columnas
    driver.execute_script("""
        var c = document.querySelector('.table-responsive') || document.querySelector('table') || document.body;
        if (c) c.scrollLeft = c.scrollWidth;
    """)
    time.sleep(1.5)

    soup = BeautifulSoup(driver.page_source, 'html.parser')
    ths = soup.find_all('th')
    indice = -1
    for i, th in enumerate(ths):
        texto = normalizar(th.get_text(strip=True))
        if texto == abreviatura.upper() and '/' not in texto:
            indice = i
            break
    if indice == -1:
        for i, th in enumerate(ths):
            texto = normalizar(th.get_text(strip=True))
            if texto.startswith(abreviatura.upper()) and '/' not in texto:
                indice = i
                break
    if indice == -1:
        return None, -1

    ths_selenium = driver.find_elements(By.TAG_NAME, "th")
    if indice >= len(ths_selenium):
        return None, -1
    return ths_selenium[indice], indice


def verificar_ordenamiento(driver, indice_columna, menor_es_mejor):
    """
    Lee los valores de la columna objetivo en las primeras filas
    y verifica si están ordenados correctamente.
    """
    soup = BeautifulSoup(driver.page_source, 'html.parser')
    tablas = soup.find_all('table')
    if not tablas:
        return False
    tabla = max(tablas, key=lambda t: len(t.find_all('tr')))
    filas = tabla.find_all('tr')[1:]

    valores = []
    for fila in filas[:10]:
        celdas = fila.find_all('td')
        if len(celdas) > indice_columna:
            texto = celdas[indice_columna].get_text(strip=True)
            if texto and texto not in ['-', '', 'N/A']:
                try:
                    valores.append(float(texto.replace(',', '.')))
                except ValueError:
                    pass

    if len(valores) < 2:
        return False

    if menor_es_mejor:
        return valores[0] <= min(valores[1:])
    return valores[0] >= max(valores[1:])


def ordenar_columna(driver, abreviatura, menor_es_mejor=False, max_intentos=3):
    """
    Hace clic en la columna objetivo y verifica que se ordenó bien.
    Si no se ordenó, reintenta hasta max_intentos veces.
    Devuelve True si logró ordenar, False si no.
    """
    th, indice = buscar_th_por_abreviatura(driver, abreviatura)
    if th is None:
        print(f"   ❌ No se encontró columna '{abreviatura}'")
        return False

    # Scroll de vuelta al inicio para ver las filas ordenadas
    driver.execute_script("window.scrollTo(0, 0);")
    time.sleep(1)

    for intento in range(1, max_intentos + 1):
        print(f"   🎯 Intento {intento}: clic en '{abreviatura}'")
        clic_javascript(driver, th)

        if verificar_ordenamiento(driver, indice, menor_es_mejor):
            print(f"   ✅ Tabla ordenada correctamente")
            return True
        print(f"   ⚠️ No se ordenó, reintentando...")
        time.sleep(1)

    print(f"   ❌ No se pudo ordenar tras {max_intentos} intentos")
    return False
