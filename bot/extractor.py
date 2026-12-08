# ==========================================
# EXTRACTOR: leer filas de la tabla
# ==========================================
import re
import time
from bs4 import BeautifulSoup
from selenium.webdriver.common.by import By
from .config import MAPA_EQUIPOS, PALABRAS_EQUIPO
from .helpers import (
    normalizar, es_palabra_equipo, limpiar_nombre,
    formatear_nombre, rescatar_abreviatura
)

MAX_PAGINAS = 5  # Límite de seguridad para evitar bucles infinitos


def extraer_jugadores_pagina(driver, idx_valor):
    """
    Extrae todos los jugadores de la página actual.
    Devuelve una lista de diccionarios con nombre, equipo, valor.
    """
    soup = BeautifulSoup(driver.page_source, 'html.parser')
    tablas = soup.find_all('table')
    if not tablas:
        return []

    tabla = max(tablas, key=lambda t: len(t.find_all('tr')))
    filas = tabla.find_all('tr')[1:]  # Saltar encabezado

    jugadores = []
    for fila in filas:
        celdas = fila.find_all('td')
        if len(celdas) < 2:
            continue

        # Leer nombre (primera celda) y equipo (segunda celda)
        nombre_raw = celdas[0].get_text(strip=True)
        equipo_raw = celdas[1].get_text(strip=True)

        # Leer valor de la columna objetivo
        if idx_valor < len(celdas):
            valor_celda = celdas[idx_valor].get_text(strip=True)
        else:
            valor_celda = "0"

        # Limpiar nombre (quitar posición, símbolos, paréntesis)
        nombre_limpio = limpiar_nombre(nombre_raw)

        # Validar: descartar si es muy corto o es un equipo
        if not nombre_limpio or len(nombre_limpio) < 3:
            continue
        if es_palabra_equipo(nombre_limpio):
            continue

        # Rescatar abreviatura si el equipo está vacío
        if not equipo_raw:
            abrev_rescatada = rescatar_abreviatura(nombre_raw)
            if abrev_rescatada:
                equipo_raw = abrev_rescatada

        # Formatear nombre: "Carlos Pérez" -> "C. Pérez"
        nombre_formateado = formatear_nombre(nombre_limpio)

        # Determinar clave y abreviación del equipo
        equipo_key, abrev_equipo = identificar_equipo(equipo_raw)

        # Convertir valor a número
        valor = "0"
        if valor_celda and valor_celda not in ['-', '', 'N/A']:
            try:
                float(valor_celda.replace(',', '.'))
                valor = valor_celda
            except ValueError:
                valor = "0"

        jugadores.append({
            "nombre": f"{nombre_formateado} ({abrev_equipo})",
            "equipo": equipo_key,
            "valor": valor,
            "valor_numerico": float(valor.replace(',', '.'))
        })

    return jugadores


def identificar_equipo(equipo_raw):
    """
    Busca en el mapa de equipos la clave y abreviación.
    Devuelve (clave, abrev) o ('leones', 'CAR') por defecto.
    """
    equipo_norm = normalizar(equipo_raw)

    # Si es abreviatura de 3 letras
    if equipo_norm in PALABRAS_EQUIPO and len(equipo_norm) == 3:
        for nombre_web, datos in MAPA_EQUIPOS.items():
            if datos['abrev'] == equipo_norm:
                return datos['clave'], datos['abrev']

    # Si es nombre completo o parcial
    for nombre_web, datos in MAPA_EQUIPOS.items():
        if nombre_web.lower() in equipo_raw.lower():
            return datos['clave'], datos['abrev']

    # Por defecto: Leones del Caracas
    return 'leones', 'CAR'


def hay_siguiente_pagina(driver):
    """
    Busca el botón "Siguiente" en la paginación.
    Devuelve el elemento si existe, None si no.
    """
    try:
        # Buscar en contenedores de paginación típicos
        paginadores = driver.find_elements(By.CSS_SELECTOR, ".pagination, .pager, [class*='pagin']")
        for pag in paginadores:
            botones = pag.find_elements(By.TAG_NAME, "a")
            for btn in botones:
                texto = btn.text.strip().lower()
                if 'siguiente' in texto or 'next' in texto or '»' in texto:
                    # Verificar que no esté deshabilitado
                    if 'disabled' not in btn.get_attribute('class').lower():
                        return btn
    except Exception:
        pass
    return None


def extraer_todos_los_jugadores(driver, idx_valor, nombre_categoria):
    """
    Navega todas las páginas y extrae todos los jugadores.
    Devuelve la lista completa sin duplicados.
    """
    todos_jugadores = []
    nombres_vistos = set()
    pagina_actual = 1

    while pagina_actual <= MAX_PAGINAS:
        print(f"   📄 Extrayendo página {pagina_actual}...")
        jugadores_pagina = extraer_jugadores_pagina(driver, idx_valor)
        print(f"      ✅ {len(jugadores_pagina)} jugadores extraídos")

        # Filtrar duplicados
        nuevos = 0
        for j in jugadores_pagina:
            if j['nombre'] not in nombres_vistos:
                todos_jugadores.append(j)
                nombres_vistos.add(j['nombre'])
                nuevos += 1

        print(f"      🆕 {nuevos} jugadores nuevos (total: {len(todos_jugadores)})")

        # Si no hay jugadores nuevos, detenerse
        if nuevos == 0:
            print(f"      🏁 No hay más jugadores nuevos")
            break

        # Buscar botón "Siguiente"
        btn_siguiente = hay_siguiente_pagina(driver)
        if btn_siguiente:
            print(f"      🔄 Yendo a página {pagina_actual + 1}...")
            from .navegador import clic_javascript
            clic_javascript(driver, btn_siguiente)
            pagina_actual += 1
        else:
            print(f"      🏁 No hay botón siguiente")
            break

    print(f"   📊 Total de jugadores únicos: {len(todos_jugadores)}")
    return todos_jugadores
