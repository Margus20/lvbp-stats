import os
import requests
import base64
import time
import re
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC

# ==========================================
# CONFIGURACIÓN DEL BOT
# ==========================================
TOKEN = os.environ.get('GITHUB_TOKEN') or os.environ.get('GH_TOKEN')

if not TOKEN:
    print("❌ ERROR: No se encontró el token.")
    exit(1)

REPO_OWNER = 'Margus20'
REPO_NAME = 'lvbp-stats'
FILE_PATH = 'js/datos/lideres.js'
URL_LVBP = 'https://stats.lvbp.com/lideres.php'

# Traductor de equipos
MAPA_EQUIPOS = {
    'Tigres de Aragua': {'clave': 'tigres', 'abrev': 'ARA'},
    'Tigres': {'clave': 'tigres', 'abrev': 'ARA'},
    'Leones del Caracas': {'clave': 'leones', 'abrev': 'CAR'},
    'Leones': {'clave': 'leones', 'abrev': 'CAR'},
    'Navegantes del Magallanes': {'clave': 'navegantes', 'abrev': 'MAG'},
    'Magallanes': {'clave': 'navegantes', 'abrev': 'MAG'},
    'Cardenales de Lara': {'clave': 'cardenales', 'abrev': 'LAR'},
    'Cardenales': {'clave': 'cardenales', 'abrev': 'LAR'},
    'Bravos de Margarita': {'clave': 'bravos', 'abrev': 'MAR'},
    'Bravos': {'clave': 'bravos', 'abrev': 'MAR'},
    'Tiburones de La Guaira': {'clave': 'tiburones', 'abrev': 'LAG'},
    'Tiburones': {'clave': 'tiburones', 'abrev': 'LAG'},
    'Caribes de Anzoátegui': {'clave': 'caribes', 'abrev': 'ANZ'},
    'Caribes': {'clave': 'caribes', 'abrev': 'ANZ'},
    'Águilas del Zulia': {'clave': 'aguilas', 'abrev': 'ZUL'},
    'Águilas': {'clave': 'aguilas', 'abrev': 'ZUL'},
    'Zulia': {'clave': 'aguilas', 'abrev': 'ZUL'}
}

# 🆕 LISTA NEGRA: palabras que NUNCA son nombre de jugador (son equipos/abreviaturas)
# Esto evita el bug de "L. Tigres (CAR)"
PALABRAS_EQUIPO = {
    'TIGRES', 'LEONES', 'NAVEGANTES', 'MAGALLANES', 'CARDENALES',
    'BRAVOS', 'TIBURONES', 'CARIBES', 'AGUILAS', 'ZULIA',
    'ARAGUA', 'CARACAS', 'MARGARITA', 'GUAIRA', 'ANZOATEGUI',
    'ANZOÁTEGUI', 'LARA', 'GUAIRA',
    'ARA', 'CAR', 'MAG', 'LAR', 'MAR', 'LAG', 'ANZ', 'ZUL'
}

# 🆕 Palabras de posición en el campo que tampoco son nombre
PALABRAS_POSICION = {
    'LF', 'CF', 'RF', 'SS', '1B', '2B', '3B', 'DH', 'C', 'P', 'OF', 'IF', 'SPR'
}

# ✅ BATEO - SOLO PESTAÑA "Bateo" (11 datos)
ESTADISTICAS_BATEO = {
    'jonrones': 'HR',
    'hits': 'H',
    'dobles': '2B',
    'triples': '3B',
    'impulsadas': 'CI',
    'basesRobadas': 'BR',
    'basesPorBolas': 'BB',
    'ponchesBateo': 'K',
    'average': 'AVE',
    'slugging': 'SLG',
    'ops': 'OPS'
}

# ✅ PITCHEO - SOLO PESTAÑA "Pitcheo" (8 datos)
ESTADISTICAS_PITCHEO = {
    'efectividad': 'EFE',
    'victorias': 'G',
    'salvados': 'SV',
    'inningsLanzados': 'IP',
    'ponchesPitching': 'K',
    'hold': 'HLD',
    'whip': 'WHIP',
    'averageContra': 'AVE'
}

# 📉 ESTADÍSTICAS DONDE "MENOR ES MEJOR" (se ordenan ascendente)
ESTADISTICAS_MENOR_ES_MEJOR = ['efectividad', 'whip', 'averageContra']

# 🆕 Texto de encabezado que indica la columna de JUGADOR y de EQUIPO
CABECERA_JUGADOR = ['JUGADOR', 'PLAYER', 'NOMBRE', 'NAME']
CABECERA_EQUIPO = ['EQUIPO', 'TEAM', 'ABREV', 'ABREVIATURA', 'ABREVIATURA EQUIPO', 'ESCUDRO']

def normalizar(texto):
    """Limpia un texto de encabezado: mayúsculas, sin espacios raros."""
    if not texto:
        return ""
    return re.sub(r'\s+', ' ', texto.strip().upper())

def es_palabra_equipo(texto):
    """🆕 Verifica si un texto es en realidad un equipo/abreviatura, no un jugador."""
    t = normalizar(texto)
    # Quitamos el "(CAR)" del final si existe para revisar la parte del nombre
    t_sin_abrev = re.sub(r'\(.*?\)', '', t).strip()
    tokens = t_sin_abrev.replace('.', ' ').split()
    for tok in tokens:
        if tok in PALABRAS_EQUIPO or tok in PALABRAS_POSICION:
            return True
    # Si el texto completo es una abreviatura de equipo
    if t in PALABRAS_EQUIPO:
        return True
    return False

def cambiar_a_pitcheo(driver):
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
        print(f"❌ Error: {e}")
        return False

def hacer_clic_en_pestania(driver, nombre_pestania):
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
        print(f"❌ Error: {e}")
        return False

def hacer_clic_en_columna(driver, abreviatura, categoria):
    """
    🆕 CORREGIDO: Ahora devuelve el TEXTO del encabezado encontrado (no el índice).
    Busca columna con prioridad: EXACTA > SIN / > CON /.
    Al retornar el texto, la extracción posterior se guía por el encabezado real,
    eliminando el desfase entre th y td.
    """
    try:
        print(f"🔍 Buscando columna '{abreviatura}'...")

        # Scroll horizontal máximo
        driver.execute_script("""
            var container = document.querySelector('.table-responsive') || document.querySelector('table') || document.body;
            if (container) container.scrollLeft = container.scrollWidth;
        """)
        time.sleep(2)

        soup = BeautifulSoup(driver.page_source, 'html.parser')
        tablas = soup.find_all('table')
        if not tablas:
            print("❌ No hay tablas en la página")
            return None

        # Usamos la tabla más grande (la de líderes)
        tabla = max(tablas, key=lambda t: len(t.find_all('tr')))
        encabezados = tabla.find_all('th')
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

        # 3️⃣ PRIORIDAD 3: Contiene la abreviatura (solo si no encontró las anteriores)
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
                driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'center', inline: 'center'});", encabezados_selenium[indice_columna])
                time.sleep(0.5)
                driver.execute_script("arguments[0].click();", encabezados_selenium[indice_columna])
                time.sleep(2.5)

                if categoria in ESTADISTICAS_MENOR_ES_MEJOR:
                    print(f"📉 '{categoria}' es 'menor es mejor'. Segundo clic...")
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

        # 🆕 Retornamos el TEXTO del encabezado, no el índice
        return texto_encontrado
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return None

def mapear_encabezados(tabla_soup):
    """
    🆕 Construye un mapa {texto_normalizado_del_th: indice} para la tabla dada.
    Así leemos las columnas por su nombre real, no por posición a ciegas.
    """
    ths = tabla_soup.find_all('th')
    mapa = {}
    for i, th in enumerate(ths):
        texto = normalizar(th.get_text(strip=True))
        if texto and texto not in mapa:
            mapa[texto] = i
    return mapa, len(ths)

def buscar_indice_por_textos(mapa, textos_posibles):
    """🆕 Devuelve el índice del th cuyo texto coincida con alguna de las variantes."""
    for t in textos_posibles:
        tn = normalizar(t)
        if tn in mapa:
            return mapa[tn]
    # Búsqueda por "contiene"
    for t in textos_posibles:
        tn = normalizar(t)
        for k, v in mapa.items():
            if tn in k:
                return v
    return -1

def extraer_TODOS_los_jugadores(driver, texto_columna_objetivo, nombre_categoria):
    """
    🆕 CORREGIDO: Lee las columnas por el TEXTO del encabezado, no por índice numérico,
    y valida que el nombre detectado no sea un equipo/posición.
    """
    try:
        driver.execute_script("""
            var container = document.querySelector('.table-responsive') || document.querySelector('table');
            if (container) container.scrollLeft = 0;
            window.scrollTo(0, 0);
        """)
        time.sleep(1.5)

        soup = BeautifulSoup(driver.page_source, 'html.parser')
        tablas = soup.find_all('table')
        if not tablas:
            return []

        tabla = max(tablas, key=lambda t: len(t.find_all('tr')))
        filas = tabla.find_all('tr')
        if len(filas) < 2:
            return []

        # 🆕 Mapa de encabezados de ESTA tabla (se lee después del clic, ya ordenada)
        mapa, num_ths = mapear_encabezados(tabla)

        # 🆕 Índice de la columna de VALOR por su texto real
        idx_valor = mapa.get(normalizar(texto_columna_objetivo), -1)
        if idx_valor == -1:
            # fallback: contiene
            idx_valor = buscar_indice_por_textos(mapa, [texto_columna_objetivo])

        # 🆕 Índices de nombre y equipo por encabezado de texto
        idx_nombre = buscar_indice_por_textos(mapa, CABECERA_JUGADOR)
        idx_equipo = buscar_indice_por_textos(mapa, CABECERA_EQUIPO)

        # 🆕 Si la página no tiene encabezados "Jugador/Equipo", usamos heurística VALIDADA
        if idx_nombre == -1:
            # Heurística: el nombre suele ser la primera celda con texto alfabético
            # que NO sea equipo/posición. La detectamos fila por fila más abajo.
            idx_nombre = -2  # marca "detectar en vivo"

        jugadores = []
        filas_cuerpo = filas[1:]  # saltamos la fila de encabezado
        for fila in filas_cuerpo[:60]:
            celdas = fila.find_all('td')
            if not celdas or len(celdas) < 2:
                continue

            # 🆕 Alineación por la derecha si th y td no coinciden en cantidad
            offset = 0
            if num_ths != len(celdas) and num_ths > len(celdas):
                offset = num_ths - len(celdas)  # faltan celdas, alineamos a la derecha

            def leer(idx):
                if idx < 0:
                    return ""
                real = idx - offset
                if 0 <= real < len(celdas):
                    return celdas[real].get_text(strip=True)
                return ""

            # --- NOMBRE ---
            if idx_nombre == -2:
                # detectar en vivo: primera celda que parezca nombre de persona
                nombre_raw = ""
                for i in range(min(4, len(celdas))):
                    t = celdas[i].get_text(strip=True)
                    if (len(t) >= 3 and not t.isdigit() and not t.replace('.', '').isdigit()
                            and not es_palabra_equipo(t)):
                        nombre_raw = t
                        break
            else:
                nombre_raw = leer(idx_nombre)

            # --- EQUIPO ---
            if idx_equipo == -1:
                # detectar en vivo: celda que sea abreviatura de 3 letras o nombre de equipo
                equipo_raw = ""
                for i in range(min(5, len(celdas))):
                    t = celdas[i].get_text(strip=True)
                    tn = normalizar(t)
                    if tn in PALABRAS_EQUIPO and len(t) <= 4:
                        equipo_raw = t
                        break
                    for nombre_web in MAPA_EQUIPOS.keys():
                        if nombre_web.lower() in t.lower():
                            equipo_raw = t
                            break
                    if equipo_raw:
                        break
            else:
                equipo_raw = leer(idx_equipo)

            # 🆕 VALIDACIÓN: si el "nombre" es en realidad un equipo/posición, descartamos la fila
            if not nombre_raw or es_palabra_equipo(nombre_raw):
                continue

            # 🆕 VALIDACIÓN: si el equipo está vacío o es basura, intentar rescatar
            if not equipo_raw:
                # buscar abreviatura dentro del propio nombre_raw (ej: "Carlos Pérez (CAR)")
                m = re.search(r'\(([A-Z]{3})\)', nombre_raw)
                if m:
                    equipo_raw = m.group(1)
                    nombre_raw = re.sub(r'\(.*?\)', '', nombre_raw).strip()

            # Limpiar nombre: quitar símbolos y posición al final
            nombre_limpio = nombre_raw.replace('#', '').replace('*', '').strip()
            posiciones_finales = [' 1B', ' 2B', ' 3B', ' SS', ' LF', ' CF', ' RF', ' C', ' DH', ' P']
            for pos in posiciones_finales:
                if nombre_limpio.endswith(pos):
                    nombre_limpio = nombre_limpio[:-len(pos)].strip()
                    break

            # Quitar paréntesis de equipo si quedaron pegados al nombre
            nombre_limpio = re.sub(r'\(.*?\)', '', nombre_limpio).strip()

            if not nombre_limpio or len(nombre_limpio) < 3:
                continue
            if 'publicidad' in (equipo_raw or '').lower():
                continue

            # Formatear nombre: "Carlos Pérez" -> "C. Pérez"
            partes = nombre_limpio.split()
            if len(partes) >= 2:
                inicial = partes[0][0].upper() + "."
                resto = " ".join(partes[1:])
                nombre_formateado = f"{inicial} {resto}"
            else:
                nombre_formateado = nombre_limpio

            # Determinar equipo
            equipo_key = 'leones'
            abrev_equipo = 'CAR'
            equipo_norm = normalizar(equipo_raw)
            if equipo_norm in PALABRAS_EQUIPO and len(equipo_norm) == 3:
                # es abreviatura directa
                for nombre_web, datos in MAPA_EQUIPOS.items():
                    if datos['abrev'] == equipo_norm:
                        equipo_key = datos['clave']
                        abrev_equipo = datos['abrev']
                        break
            else:
                for nombre_web, datos in MAPA_EQUIPOS.items():
                    if nombre_web.lower() in (equipo_raw or '').lower():
                        equipo_key = datos['clave']
                        abrev_equipo = datos['abrev']
                        break

            nombre_final = f"{nombre_formateado} ({abrev_equipo})"

            # 🆕 LECTURA POR TEXTO DE ENCABEZADO (no por índice a ciegas)
            valor = "0"
            if idx_valor >= 0:
                valor_celda = leer(idx_valor)
                if valor_celda in ['-', '', 'N/A', None]:
                    valor = "0"
                else:
                    try:
                        float(valor_celda.replace(',', '.'))
                        valor = valor_celda
                    except ValueError:
                        valor = "0"
            else:
                # fallback: última celda numérica de la fila
                for i in range(len(celdas) - 1, -1, -1):
                    t = celdas[i].get_text(strip=True)
                    try:
                        float(t.replace(',', '.'))
                        valor = t
                        break
                    except ValueError:
                        continue

            jugadores.append({
                "nombre": nombre_final,
                "equipo": equipo_key,
                "valor": valor,
                "valor_numerico": float(valor.replace(',', '.'))
            })

        print(f"📊 Extraídos {len(jugadores)} jugadores para {nombre_categoria}")
        return jugadores
    except Exception as e:
        print(f"❌ Error al extraer: {e}")
        import traceback
        traceback.print_exc()
        return []

def ordenar_y_tomar_top3(jugadores, categoria):
    """Ordena los jugadores matemáticamente y toma los 3 primeros."""
    if not jugadores:
        return []

    menor_es_mejor = categoria in ESTADISTICAS_MENOR_ES_MEJOR

    if menor_es_mejor:
        jugadores_ordenados = sorted(jugadores, key=lambda x: x['valor_numerico'])
    else:
        jugadores_ordenados = sorted(jugadores, key=lambda x: x['valor_numerico'], reverse=True)

    top3 = jugadores_ordenados[:3]

    for i, jugador in enumerate(top3, 1):
        jugador['posicion'] = i

    return top3

def categoria_sospechosa(nombre, top3):
    """
    🆕 Red de seguridad: detecta si una categoría salió corrupta.
    Sospechosa si está vacía, si todos los valores son 0, o si algún nombre es equipo.
    """
    if not top3:
        return True
    todos_cero = all(str(t['valor']) in ['0', '0.0', '0.00'] for t in top3)
    # Para EFE/WHIP/AVE el 0 sí puede ser válido (blanqueos), pero no para todos a la vez
    nombres_malos = any(es_palabra_equipo(t['nombre']) for t in top3)
    return todos_cero or nombres_malos

def obtener_datos_lvbp():
    print(f"📡 Conectando a {URL_LVBP}...")

    chrome_options = Options()
    chrome_options.add_argument("--headless")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--window-size=1920,1080")

    try:
        driver = webdriver.Chrome(options=chrome_options)
        driver.get(URL_LVBP)

        print("⏳ Esperando carga...")
        WebDriverWait(driver, 15).until(EC.presence_of_element_located((By.TAG_NAME, "table")))
        time.sleep(2)

 
