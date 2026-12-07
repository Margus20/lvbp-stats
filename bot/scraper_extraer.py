Mantener pulsando 99# ==========================================
# SCRAPER: EXTRACCIÓN DE DATOS (CON DEBUG DE TABLAS)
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
    for t in textos_posibles:
        tn = normalizar(t)
        for k, v in mapa.items():
            if tn in k:
                return v
    return -1


def extraer_TODOS_los_jugadores(driver, texto_columna_objetivo, nombre_categoria):
    """
    Lee las columnas por el TEXTO del encabezado.
    🆕 CON DEBUG DE TABLAS para identificar cuál está leyendo.
    """
    try:
        driver.execute_script("window.scrollTo(0, 0);")
        time.sleep(1.5)

        soup = BeautifulSoup(driver.page_source, 'html.parser')
        tablas = soup.find_all('table')
        if not tablas:
            return []

        # 🆕 DEBUG: Mostrar información de todas las tablas
        print(f"\n🔍 DEBUG {nombre_categoria}: Total de tablas encontradas: {len(tablas)}")
        for i, t in enumerate(tablas):
            num_filas = len(t.find_all('tr'))
            ths = t.find_all('th')
            encabezados = [normalizar(th.get_text(strip=True)) for th in ths[:10]]
            print(f"   Tabla {i}: {num_filas} filas, encabezados: {encabezados}")

        tabla = max(tablas, key=lambda t: len(t.find_all('tr')))
        filas = tabla.find_all('tr')
        if len(filas) < 2:
            return []

        mapa, num_ths = mapear_encabezados(tabla)

        idx_valor = mapa.get(normalizar(texto_columna_objetivo), -1)
        if idx_valor == -1:
            idx_valor = buscar_indice_por_textos(mapa, [texto_columna_objetivo])

        idx_nombre = buscar_indice_por_textos(mapa, CABECERA_JUGADOR)
        idx_equipo = buscar_indice_por_textos(mapa, CABECERA_EQUIPO)

        if idx_nombre == -1:
            idx_nombre = -2

        print(f"\n🔍 DEBUG {nombre_categoria}: idx_nombre={idx_nombre}, idx_equipo={idx_equipo}, idx_valor={idx_valor}")

        jugadores = []
        fila_num = 0
        for fila in filas[1:][:60]:
            celdas = fila.find_all('td')
            if not celdas or len(celdas) < 2:
                continue

            offset = max(0, num_ths - len(celdas))

            def leer(idx):
                if idx < 0:
                    return ""
                real = idx - offset
                if 0 <= real < len(celdas):
                    return celdas[real].get_text(strip=True)
                return ""

            # --- NOMBRE (crudo) ---
            if idx_nombre == -2:
                nombre_raw = ""
                for i in range(min(4, len(celdas))):
                    t = celdas[i].get_text(strip=True)
                    if len(t) >= 3 and not t.isdigit() and not t.replace('.', '').isdigit():
                        nombre_raw = t
                        break
            else:
                nombre_raw = leer(idx_nombre)

            # --- EQUIPO (crudo) ---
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

            # DEBUG: Mostrar primeras 10 filas
            fila_num += 1
            if fila_num <= 10:
                print(f"\n🔍 DEBUG Fila {fila_num}:")
                print(f"   nombre_raw = [{nombre_raw}]")
                print(f"   equipo_raw = [{equipo_raw}]")
                print(f"   Primeras celdas: {[c.get_text(strip=True)[:20] for c in celdas[:5]]}")

            # PASO 1: LIMPIAR
            nombre_limpio = nombre_raw.replace('#', '').replace('*', '').strip()
            nombre_limpio = re.sub(r'\s*(?:1B|2B|3B|SS|LF|CF|RF|C|DH|P)\s*$', '', nombre_limpio).strip()
            nombre_limpio = re.sub(r'\(.*?\)', '', nombre_limpio).strip()

            if fila_num <= 10:
                print(f"   nombre_limpio = [{nombre_limpio}]")

            # PASO 2: Rescatar abreviatura
            if not equipo_raw:
                m = re.search(r'\(([A-Z]{3})\)', nombre_raw)
                if m:
                    equipo_raw = m.group(1)

            # PASO 3: VALIDAR
            if not nombre_limpio or len(nombre_limpio) < 3:
                if fila_num <= 10:
                    print(f"   ❌ DESCARTADO: nombre muy corto")
                continue
            if es_palabra_equipo(nombre_limpio):
                if fila_num <= 10:
                    print(f"   ❌ DESCARTADO: es_palabra_equipo() = True")
                continue
            if 'publicidad' in (equipo_raw or '').lower():
                continue

            # Formatear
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

            # Leer valor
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

            jugadores.append({
                "nombre": nombre_final,
                "equipo": equipo_key,
                "valor": valor,
                "valor_numerico": float(valor.replace(',', '.'))
            })

            if fila_num <= 10:
                print(f"   ✅ ACEPTADO: {nombre_final} = {valor}")

        print(f"\n📊 Extraídos {len(jugadores)} jugadores para {nombre_categoria}")
        return jugadores
    except Exception as e:
        print(f"❌ Error al extraer: {e}")
        import traceback
        traceback.print_exc()
        return []
