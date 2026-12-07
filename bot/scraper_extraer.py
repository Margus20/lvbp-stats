# ==========================================
# SCRAPER: EXTRACCIÓN DE DATOS
# ==========================================
import re
import time
from bs4 import BeautifulSoup
from .config import MAPA_EQUIPOS, CABECERA_JUGADOR, CABECERA_EQUIPO, PALABRAS_EQUIPO
from .helpers import normalizar, es_palabra_equipo


def mapear_encabezados(tabla_soup):
    """Construye un mapa {texto_normalizado_del_th: indice}."""
    ths = tabla_soup.find_all('th')
    mapa = {}
    for i, th in enumerate(ths):
        texto = normalizar(th.get_text(strip=True))
        if texto and texto not in mapa:
            mapa[texto] = i
    return mapa, len(ths)


def buscar_indice_por_textos(mapa, textos_posibles):
    """Devuelve el índice del th cuyo texto coincida con alguna variante."""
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
    Lee las columnas por el TEXTO del encabezado y valida que el nombre
    detectado no sea un equipo/posición.
    """
    try:
        # Scroll al inicio para asegurar carga
        driver.execute_script("window.scrollTo(0, 0);")
        time.sleep(1.5)

        soup = BeautifulSoup(driver.page_source, 'html.parser')
        tablas = soup.find_all('table')
        if not tablas:
            return []

        tabla = max(tablas, key=lambda t: len(t.find_all('tr')))
        filas = tabla.find_all('tr')
        if len(filas) < 2:
            return []

        mapa, num_ths = mapear_encabezados(tabla)

        # Índices por texto real
        idx_valor = mapa.get(normalizar(texto_columna_objetivo), -1)
        if idx_valor == -1:
            idx_valor = buscar_indice_por_textos(mapa, [texto_columna_objetivo])

        idx_nombre = buscar_indice_por_textos(mapa, CABECERA_JUGADOR)
        idx_equipo = buscar_indice_por_textos(mapa, CABECERA_EQUIPO)

        if idx_nombre == -1:
            idx_nombre = -2  # marca "detectar en vivo"

        jugadores = []
        for fila in filas[1:][:60]:
            celdas = fila.find_all('td')
            if not celdas or len(celdas) < 2:
                continue

            # Alineación si th y td no coinciden en cantidad
            offset = max(0, num_ths - len(celdas))

            def leer(idx):
                if idx < 0: return ""
                real = idx - offset
                if 0 <= real < len(celdas):
                    return celdas[real].get_text(strip=True)
                return ""

            # --- NOMBRE ---
            if idx_nombre == -2:
                nombre_raw = ""
                for i in range(min(4, len(celdas))):
                    t = celdas[i].get_text(strip=True)
                    if (len(t) >= 3 and not t.isdigit() and not t.replace('.','').isdigit()
                            and not es_palabra_equipo(t)):
                        nombre_raw = t
                        break
            else:
                nombre_raw = leer(idx_nombre)

            # --- EQUIPO ---
            if idx_equipo == -1:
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

            # 🛡️ VALIDACIÓN: descartar si el "nombre" es en realidad un equipo
            if not nombre_raw or es_palabra_equipo(nombre_raw):
                continue

            # Rescatar abreviatura si el equipo está vacío
            if not equipo_raw:
                m = re.search(r'\(([A-Z]{3})\)', nombre_raw)
                if m:
                    equipo_raw = m.group(1)
                    nombre_raw = re.sub(r'\(.*?\)', '', nombre_raw).strip()

            # Limpiar nombre
            nombre_limpio = nombre_raw.replace('#', '').replace('*', '').strip()
            # 🆕 Sin espacios al inicio: detecta "MuzziottiRF" y lo convierte en "Muzziotti"
            posiciones_finales = ['1B', '2B', '3B', 'SS', 'LF', 'CF', 'RF', 'C', 'DH', 'P']
            for pos in posiciones_finales:
                if nombre_limpio.endswith(pos):
                    nombre_limpio = nombre_limpio[:-len(pos)].strip()
                    break

            nombre_limpio = re.sub(r'\(.*?\)', '', nombre_limpio).strip()
            if not nombre_limpio or len(nombre_limpio) < 3:
                continue
            if 'publicidad' in (equipo_raw or '').lower():
                continue

            # Formatear: "Carlos Pérez" -> "C. Pérez"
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

            # Leer valor por texto de encabezado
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
                # Fallback: última celda numérica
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
