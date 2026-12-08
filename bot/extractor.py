# ==========================================
# EXTRACTOR: leer filas de la tabla con Playwright
# ==========================================
import re
import time
from bs4 import BeautifulSoup
from .config import MAPA_EQUIPOS, PALABRAS_EQUIPO
from .helpers import (
    normalizar, es_palabra_equipo, limpiar_nombre,
    formatear_nombre, rescatar_abreviatura
)

MAX_PAGINAS = 5  # Límite de seguridad absoluto


def extraer_jugadores_pagina(page, idx_valor):
    """
    Extrae todos los jugadores de la página actual usando BeautifulSoup.
    Devuelve una lista de diccionarios con nombre, equipo, valor.
    """
    soup = BeautifulSoup(page.content(), 'html.parser')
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


def hay_siguiente_pagina(page):
    """
    Busca el botón "Siguiente" en la paginación.
    Devuelve el locator si existe, None si no.
    """
    try:
        botones = page.locator("a").all()
        for btn in botones:
            try:
                texto = btn.inner_text().strip().lower()
                if 'siguiente' in texto or 'next' in texto or '»' in texto:
                    clase = btn.get_attribute('class') or ''
                    if 'disabled' not in clase.lower():
                        return btn
            except Exception:
                continue
    except Exception:
        pass
    return None


def obtener_total_paginas(page):
    """
    Lee el texto "Página X de Y" del pie de la tabla y devuelve Y.
    Si no lo encuentra, devuelve None (y se usa MAX_PAGINAS como respaldo).
    """
    try:
        soup = BeautifulSoup(page.content(), 'html.parser')
        # Buscar el texto en cualquier elemento de la página
        texto_completo = soup.get_text()
        # Patrón: "Página 1 de 2" o "Página 1 de 2"
        match = re.search(r'Página\s+\d+\s+de\s+(\d+)', texto_completo, re.IGNORECASE)
        if match:
            total = int(match.group(1))
            if 1 <= total <= MAX_PAGINAS:
                return total
    except Exception:
        pass
    return None


def extraer_todos_los_jugadores(page, idx_valor, nombre_categoria):
    """
    Navega las páginas indicadas por el pie de la tabla ("Página X de Y")
    y extrae todos los jugadores sin duplicados.
    🆕 Lee el total real de páginas en lugar de intentar siempre hasta MAX_PAGINAS.
    """
    # 🆕 Detectar cuántas páginas hay realmente
    total_paginas = obtener_total_paginas(page)
    if total_paginas is not None:
        limite = total_paginas
        print(f"   📑 La tabla indica {limite} página(s) en total")
    else:
        limite = MAX_PAGINAS
        print(f"   ⚠️ No se detectó el total de páginas, usando límite de seguridad: {limite}")

    todos_jugadores = []
    nombres_vistos = set()
    pagina_actual = 1

    while pagina_actual <= limite:
        print(f"   📄 Extrayendo página {pagina_actual} de {limite}...")
        jugadores_pagina = extraer_jugadores_pagina(page, idx_valor)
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

        # Si ya llegamos al total, no intentar más
        if pagina_actual >= limite:
            print(f"      🏁 Se alcanzó el total de páginas ({limite})")
            break

        # Buscar botón "Siguiente"
        btn_siguiente = hay_siguiente_pagina(page)
        if btn_siguiente:
            print(f"      🔄 Yendo a página {pagina_actual + 1}...")
            try:
                btn_siguiente.click(timeout=5000)
                time.sleep(2)
                pagina_actual += 1
            except Exception as e:
                print(f"      ⚠️ Error al ir a siguiente página: {e}")
                break
        else:
            print(f"      🏁 No hay botón siguiente")
            break

    print(f"   📊 Total de jugadores únicos: {len(todos_jugadores)}")
    return todos_jugadores
