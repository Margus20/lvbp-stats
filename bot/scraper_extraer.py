# ==========================================
# SCRAPER: ACCIONES (clics en la página)
# ==========================================
import time
from bs4 import BeautifulSoup
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select
from .config import ESTADISTICAS_MENOR_ES_MEJOR
from .helpers import normalizar


def cambiar_a_pitcheo(driver):
    """Busca el dropdown y selecciona la opción Pitcheo."""
    try:
        print("🔄 Buscando dropdown para cambiar a Pitcheo...")
        selects = driver.find_elements(By.TAG_NAME, "select")
        for select_elem in selects:
            options = select_elem.find_elements(By.TAG_NAME, "option")
            for option in options:
                if 'pitcheo' in option.text.lower() or 'pitching' in option.text.lower():
                    print(f"✅ Encontrada opción 'Pitcheo'. Seleccionando...")
                    select = Select(select_elem)
                    select.select_by_visible_text(option.text)
                    time.sleep(3)
                    return True
        print("⚠️ No se encontró el dropdown de Pitcheo")
        return False
    except Exception as e:
        print(f"❌ Error en cambiar_a_pitcheo: {e}")
        return False


def hacer_clic_en_pestania(driver, nombre_pestania):
    """Busca y hace clic en una pestaña por su nombre de texto."""
    try:
        print(f"🔍 Buscando pestaña '{nombre_pestania}'...")
        tabs = driver.find_elements(By.CSS_SELECTOR, "a, button, [role='tab'], .nav-link")
        for tab in tabs:
            if nombre_pestania.lower() in tab.text.lower():
                print(f"✅ Encontrada. Haciendo clic...")
                driver.execute_script("arguments[0].scrollIntoView(true);", tab)
                driver.execute_script("arguments[0].click();", tab)
                time.sleep(2.5)
                return True
        print(f"⚠️ No se encontró '{nombre_pestania}'")
        return False
    except Exception as e:
        print(f"❌ Error en hacer_clic_en_pestania: {e}")
        return False


def hacer_clic_en_columna(driver, abreviatura, categoria):
    """
    Busca columna por su encabezado con prioridad EXACTA > INICIO > PARCIAL.
    🆕 CORREGIDO: Siempre hace doble clic para asegurar orden descendente.
    """
    try:
        print(f"🔍 Buscando columna '{abreviatura}'...")

        # Scroll horizontal máximo para ver todas las columnas
        driver.execute_script("""
            var container = document.querySelector('.table-responsive') || document.querySelector('table') || document.body;
            if (container) container.scrollLeft = container.scrollWidth;
        """)
        time.sleep(2)

        soup = BeautifulSoup(driver.page_source, 'html.parser')
        encabezados = soup.find_all('th')
        indice_columna = -1
        texto_encontrado = None

        # 1️⃣ PRIORIDAD 1: Coincidencia EXACTA (sin /)
        for i, encabezado in enumerate(encabezados):
            texto = normalizar(encabezado.get_text(strip=True))
            if texto == abreviatura.upper() and '/' not in texto:
                print(f"✅ Coincidencia EXACTA: '{texto}' en posición {i}")
                indice_columna = i
                texto_encontrado = texto
                break

        # 2️⃣ PRIORIDAD 2: Empieza con la abreviatura (sin /)
        if indice_columna == -1:
            for i, encabezado in enumerate(encabezados):
                texto = normalizar(encabezado.get_text(strip=True))
                if texto.startswith(abreviatura.upper()) and '/' not in texto:
                    print(f"✅ Coincidencia por inicio: '{texto}' en posición {i}")
                    indice_columna = i
                    texto_encontrado = texto
                    break

        # 3️⃣ PRIORIDAD 3: Contiene la abreviatura (último recurso)
        if indice_columna == -1:
            for i, encabezado in enumerate(encabezados):
                texto = normalizar(encabezado.get_text(strip=True))
                if abreviatura.upper() in texto and '/' not in texto:
                    print(f"⚠️ Coincidencia parcial: '{texto}' en posición {i}")
                    indice_columna = i
                    texto_encontrado = texto
                    break

        if indice_columna >= 0:
            encabezados_selenium = driver.find_elements(By.TAG_NAME, "th")
            if indice_columna < len(encabezados_selenium):
                # 🆕 PRIMER CLIC: Ordenar (puede ser ascendente o descendente)
                driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'center', inline: 'center'});", encabezados_selenium[indice_columna])
                time.sleep(0.5)
                driver.execute_script("arguments[0].click();", encabezados_selenium[indice_columna])
                time.sleep(2.5)

                # 🆕 SEGUNDO CLIC: Forzar orden descendente (mayor a menor)
                # Para categorías "menor es mejor" (EFE, WHIP, AVE), el segundo clic las pone ascendente
                # Para categorías "mayor es mejor" (HR, H, CI), el segundo clic las pone descendente
                print(f"🔄 Segundo clic para asegurar orden correcto...")
                driver.execute_script("arguments[0].click();", encabezados_selenium[indice_columna])
                time.sleep(2.5)
        else:
            print(f"❌ No se encontró NINGUNA columna para '{abreviatura}'")

        # Scroll de vuelta al inicio
        driver.execute_script("""
            var container = document.querySelector('.table-responsive') || document.querySelector('table');
            if (container) container.scrollLeft = 0;
            window.scrollTo(0, 0);
        """)
        time.sleep(1.5)

        return texto_encontrado
    except Exception as e:
        print(f"❌ Error en hacer_clic_en_columna: {e}")
        import traceback
        traceback.print_exc()
        return None
