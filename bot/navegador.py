# ==========================================
# NAVEGADOR: Playwright con comportamiento humano
# ==========================================
import random
import time
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright
from .helpers import normalizar

# Estado global del navegador (para mantener referencia)
_ESTADO = {}


def iniciar_driver():
    """Inicia Playwright y retorna el objeto page."""
    pw = sync_playwright().start()
    browser = pw.chromium.launch(
        headless=True,
        args=['--no-sandbox', '--disable-dev-shm-usage']
    )
    page = browser.new_page(viewport={'width': 1920, 'height': 1080})
    _ESTADO['pw'] = pw
    _ESTADO['browser'] = browser
    _ESTADO['page'] = page
    print("🌐 Playwright + Chromium iniciado")
    return page


def cerrar_driver(page):
    """Cierra Playwright de forma segura."""
    try:
        browser = _ESTADO.get('browser')
        pw = _ESTADO.get('pw')
        if browser:
            browser.close()
        if pw:
            pw.stop()
        print("🌐 Playwright cerrado")
    except Exception as e:
        print(f"   (aviso al cerrar: {e})")


def abrir_pagina(page, url):
    """Navega a la URL y espera a que cargue la tabla."""
    print(f"📡 Conectando a {url}...")
    page.goto(url, wait_until='networkidle', timeout=30000)
    page.wait_for_selector('table', timeout=15000)
    time.sleep(2)
    cerrar_banners(page)
    activar_minimos_legales(page)


def cerrar_banners(page):
    """Intenta cerrar banners de cookies que bloqueen la página."""
    posibles = ['aceptar', 'accept', 'acepto', 'permitir', 'de acuerdo', 'ok']
    try:
        for btn in page.locator("button, a").all():
            try:
                texto = btn.inner_text().lower().strip()
                if texto and len(texto) < 30 and any(p in texto for p in posibles):
                    btn.click(timeout=3000)
                    print(f"   🧹 Cerrado banner: '{btn.inner_text()}'")
                    time.sleep(1)
                    return True
            except Exception:
                continue
    except Exception:
        pass
    return False


def activar_minimos_legales(page):
    """Activa el checkbox 'Con Mínimos Legales' si no está activado."""
    try:
        checkboxes = page.locator("input[type='checkbox']").all()
        for cb in checkboxes:
            try:
                if cb.is_checked():
                    continue
                parent_text = cb.evaluate(
                    "el => (el.closest('label')?.innerText || el.parentElement?.innerText || '').toLowerCase()"
                )
                if 'mínimo' in parent_text or 'minimo' in parent_text:
                    cb.click(timeout=3000)
                    print("   ✅ Activado 'Con Mínimos Legales'")
                    time.sleep(1)
                    return True
            except Exception:
                continue
    except Exception:
        pass
    return False


def clic_humano(page, locator):
    """
    Simula un clic humano: scroll, pausa, clic, espera.
    Playwright ya maneja el clic como un usuario real.
    """
    try:
        locator.scroll_into_view_if_needed(timeout=5000)
        time.sleep(random.uniform(0.3, 0.7))
        locator.click(timeout=10000)
        time.sleep(random.uniform(2.0, 3.0))
        return True
    except Exception as e:
        print(f"   ⚠️ Error en clic: {e}")
        return False


def hacer_clic_en_pestana(page, nombre_pestana):
    """Busca y hace clic en una pestaña (Bateo, Pitcheo, etc.)."""
    print(f"🔍 Buscando pestaña '{nombre_pestana}'...")
    try:
        loc = page.get_by_text(nombre_pestana, exact=False).first
        if clic_humano(page, loc):
            print(f"   ✅ Clic en: '{nombre_pestana}'")
            return True
    except Exception:
        pass
    print(f"   ⚠️ No se encontró '{nombre_pestana}'")
    return False


def cambiar_a_pitcheo(page):
    """Busca el dropdown de categorías y selecciona Pitcheo."""
    print("🔄 Buscando dropdown para cambiar a Pitcheo...")
    try:
        for sel in page.locator("select").all():
            try:
                sel.select_option(label="Pitcheo")
                time.sleep(3)
                print("   ✅ Dropdown cambiado a Pitcheo")
                return True
            except Exception:
                continue
    except Exception:
        pass
    print("   ⚠️ No se encontró el dropdown de Pitcheo")
    return False


def buscar_th_por_abreviatura(page, abreviatura):
    """
    Busca el <th> cuyo texto coincida con la abreviatura.
    Devuelve (locator, indice) o (None, -1).
    """
    # Scroll horizontal para ver todas las columnas
    page.evaluate("""
        var c = document.querySelector('.table-responsive') || document.querySelector('table');
        if (c) c.scrollLeft = c.scrollWidth;
    """)
    time.sleep(1.5)

    soup = BeautifulSoup(page.content(), 'html.parser')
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

    loc = page.locator("th").nth(indice)
    return loc, indice


def verificar_ordenamiento(page, indice_columna, menor_es_mejor):
    """Verifica si la tabla está ordenada correctamente."""
    soup = BeautifulSoup(page.content(), 'html.parser')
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


def ordenar_columna(page, abreviatura, menor_es_mejor=False, max_intentos=5):
    """
    Hace clic en la columna objetivo con Playwright.
    Reintenta hasta max_intentos veces si no se ordena.
    """
    th, indice = buscar_th_por_abreviatura(page, abreviatura)
    if th is None:
        print(f"   ❌ No se encontró columna '{abreviatura}'")
        return False

    page.evaluate("window.scrollTo(0, 0);")
    time.sleep(1)

    for intento in range(1, max_intentos + 1):
        print(f"   🎯 Intento {intento}: clic en '{abreviatura}'")
        if not clic_humano(page, th):
            time.sleep(1)
            continue

        if verificar_ordenamiento(page, indice, menor_es_mejor):
            print(f"   ✅ Tabla ordenada correctamente")
            return True
        print(f"   ⚠️ No se ordenó, reintentando...")
        time.sleep(random.uniform(1.5, 2.5))

    print(f"   ❌ No se pudo ordenar tras {max_intentos} intentos")
    return False
