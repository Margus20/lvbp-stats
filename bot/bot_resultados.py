# ==========================================
# EXTRACTOR DE RESULTADOS LVBP (Playwright)
# Usa page.content() para evitar problemas
# de inyección dinámica de HTML
# ==========================================
import time
import re
import os
import requests
import base64
from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup

URL = "https://stats.lvbp.com/resultados.php"

MAPA_EQUIPOS = {
    'Tiburones': 'tiburones', 'Tiburones de La Guaira': 'tiburones',
    'Bravos': 'bravos', 'Bravos de Margarita': 'bravos',
    'Cardenales': 'cardenales', 'Cardenales de Lara': 'cardenales',
    'Águilas': 'aguilas', 'Aguilas': 'aguilas',
    'Águilas del Zulia': 'aguilas', 'Aguilas del Zulia': 'aguilas',
    'Caribes': 'caribes', 'Caribes de Anzoátegui': 'caribes',
    'Caribes de Anzoategui': 'caribes',
    'Leones': 'leones', 'Leones del Caracas': 'leones',
    'Navegantes': 'navegantes', 'Navegantes del Magallanes': 'navegantes',
    'Tigres': 'tigres', 'Tigres de Aragua': 'tigres',
}


def leer_fecha_actual(page):
    """Lee la fecha del encabezado de la pagina."""
    try:
        for linea in page.inner_text('body').splitlines():
            l = linea.strip()
            if 'de ' in l and any(m in l.lower() for m in
                ['enero','febrero','marzo','abril','mayo','junio','julio',
                 'agosto','septiembre','octubre','noviembre','diciembre']):
                return l
    except Exception:
        pass
    return ''


def contar_juegos(page):
    """Cuenta cuantas tarjetas de juego hay."""
    try:
        return page.locator(".p-2.border.rounded.bg-light").count()
    except Exception:
        return 0


def ir_dia_anterior(page):
    """Retrocede un dia con la flecha izquierda."""
    selectores = [
        "button[aria-label*='anterior' i]", "a[aria-label*='anterior' i]",
        "button[aria-label*='prev' i]", "a[aria-label*='prev' i]",
        "button:has-text('<')", "a:has-text('<')",
        "[class*='prev']", "[class*='left']",
    ]
    for sel in selectores:
        loc = page.locator(sel).first
        try:
            if loc.count() > 0 and loc.is_visible():
                loc.click(timeout=5000)
                time.sleep(2)
                return True
        except Exception:
            continue
    return False


def extraer_tarjeta_desde_html(html_tarjeta, indice=0):
    """Extrae los datos de una tarjeta de juego desde HTML completo."""
    soup = BeautifulSoup(html_tarjeta, 'html.parser')

    # Verificar que tenga tabla
    tabla = soup.find('table')
    if not tabla:
        print(f"   ⚠️ Tarjeta {indice+1}: no tiene tabla, saltando")
        return None
    
    filas = tabla.find_all('tr')
    if len(filas) < 2:
        print(f"   ⚠️ Tarjeta {indice+1}: menos de 2 filas, saltando")
        return None

    # Estado
    estado = 'Desconocido'
    es = soup.find('span', string=re.compile(
        r'Finalizado|Suspendido|Pospuesto|En vivo|Postponed|Suspended',
        re.IGNORECASE))
    if es:
        estado = es.get_text(strip=True)

    # Inning
    innings = 9
    ins = soup.find('span', string=re.compile(r'Inning\s+\d+', re.IGNORECASE))
    if ins:
        m = re.search(r'Inning\s+(\d+)', ins.get_text(strip=True), re.IGNORECASE)
        if m:
            innings = int(m.group(1))

    def leer_equipo(fila):
        c = fila.find_all('td')
        if len(c) < 2:
            return None, '0', '0', '0'
        nom = re.sub(r'\s+', ' ', c[0].get_text(strip=True)).strip()
        r = c[1].get_text(strip=True) if len(c) > 1 else '0'
        h = c[2].get_text(strip=True) if len(c) > 2 else '0'
        e = c[3].get_text(strip=True) if len(c) > 3 else '0'
        return nom, r, h, e

    v_nom, v_r, v_h, v_e = leer_equipo(filas[0])
    l_nom, l_r, l_h, l_e = leer_equipo(filas[1])
    
    if not v_nom or not l_nom:
        print(f"   ⚠️ Tarjeta {indice+1}: no se pudieron leer los equipos")
        print(f"      Fila 1 HTML: {filas[0]}")
        print(f"      Fila 2 HTML: {filas[1]}")
        return None

    # Mapear nombres
    def mapear_equipo(nombre):
        if nombre in MAPA_EQUIPOS:
            return MAPA_EQUIPOS[nombre]
        for clave, valor in MAPA_EQUIPOS.items():
            if clave.lower() in nombre.lower() or nombre.lower() in clave.lower():
                return valor
        return nombre.lower()

    v_clave = mapear_equipo(v_nom)
    l_clave = mapear_equipo(l_nom)

    # Pitchers
    pg = pp = ps = ''
    for div in soup.find_all('div', class_='col-12'):
        t = div.get_text(strip=True)
        if t.startswith('G:'):
            pg = t.replace('G:', '').strip()
        elif t.startswith('P:'):
            pp = t.replace('P:', '').strip()
        elif t.startswith('S:'):
            ps = t.replace('S:', '').strip()

    finalizado = estado.lower() in ['finalizado', 'finished', 'final']
    
    print(f"   ✅ Tarjeta {indice+1}: {v_nom} ({v_r}) vs {l_nom} ({l_r}) - {estado}")
    
    return {
        'tipo': 'juego', 'fecha': '',
        'visitante': v_clave, 'local': l_clave,
        'scoreVisitante': v_r, 'scoreLocal': l_r,
        'innings': innings, 'finalizado': finalizado,
        'pitcherGanador': pg, 'pitcherPerdedor': pp,
        'pitcherSalvador': ps, 'estado': estado.lower(),
    }


def extraer_juegos_de_ayer(page):
    """Retrocede a ayer y extrae sus juegos usando page.content()."""
    if not ir_dia_anterior(page):
        print("   ⚠️ No se pudo retroceder al dia anterior")
        return [], ''
    
    fecha_ayer = leer_fecha_actual(page)
    n = contar_juegos(page)
    print(f"   📅 Ayer: '{fecha_ayer}' con {n} contenedores detectados")
    
    if n == 0:
        return [], fecha_ayer
    
    # 🆕 Obtener TODO el HTML de la página y buscar las tarjetas con BeautifulSoup
    html_completo = page.content()
    soup = BeautifulSoup(html_completo, 'html.parser')
    
    # Buscar todos los contenedores de tarjetas
    tarjetas = soup.find_all('div', class_='p-2 border rounded bg-light')
    print(f"   🔍 Encontradas {len(tarjetas)} tarjetas en el HTML completo")
    
    juegos = []
    for i, tarjeta in enumerate(tarjetas):
        try:
            # Diagnóstico: mostrar primeros 300 chars del HTML de la tarjeta
            if i == 0:
                print(f"   📄 HTML de la primera tarjeta (primeros 300 chars):")
                print(f"      {str(tarjeta)[:300]}...")
            
            j = extraer_tarjeta_desde_html(str(tarjeta), i)
            if j:
                j['fecha'] = fecha_ayer
                juegos.append(j)
        except Exception as e:
            print(f"   ⚠️ Error extrayendo tarjeta {i+1}: {e}")
    
    return juegos, fecha_ayer


def generar_tarjeta_sin_juegos(fecha):
    """Entrada especial para dias sin partidos."""
    return {
        'tipo': 'sin_juegos', 'fecha': fecha,
        'mensaje': 'No se jugaron partidos este día',
        'estado': 'descanso', 'finalizado': True,
    }


def generar_js_resultados(todos):
    c = "// ============================================\n"
    c += "// RESULTADOS LVBP - ACTUALIZACION AUTOMATICA\n"
    c += "// ============================================\n\n"
    c += "export const RESULTADOS = [\n"
    for i, j in enumerate(todos):
        c += "    {\n"
        c += f'        "tipo": "{j["tipo"]}",\n'
        c += f'        "fecha": "{j["fecha"]}",\n'
        if j['tipo'] == 'juego':
            c += f'        "visitante": "{j["visitante"]}",\n'
            c += f'        "local": "{j["local"]}",\n'
            c += f'        "scoreVisitante": "{j["scoreVisitante"]}",\n'
            c += f'        "scoreLocal": "{j["scoreLocal"]}",\n'
            c += f'        "innings": "{j["innings"]}",\n'
            c += f'        "pitcherGanador": "{j["pitcherGanador"]}",\n'
            c += f'        "pitcherPerdedor": "{j["pitcherPerdedor"]}",\n'
            c += f'        "pitcherSalvador": "{j["pitcherSalvador"]}",\n'
        else:
            c += f'        "mensaje": "{j["mensaje"]}",\n'
        c += f'        "finalizado": {str(j["finalizado"]).lower()},\n'
        c += f'        "estado": "{j["estado"]}"\n'
        c += "    }"
        c += ",\n" if i < len(todos) - 1 else "\n"
    c += "];\n"
    return c


def subir_a_github(contenido):
    token = os.environ.get('GITHUB_TOKEN') or os.environ.get('GH_TOKEN')
    if not token:
        print("❌ No se encontró el token de GitHub")
        return False
    url = "https://api.github.com/repos/Margus20/lvbp-stats/contents/js/datos/resultados.js"
    headers = {"Authorization": f"token {token}",
               "Accept": "application/vnd.github.v3+json"}
    r = requests.get(url, headers=headers)
    sha = r.json().get('sha') if r.status_code == 200 else None
    data = {"message": "🤖 Actualización automática de resultados",
            "content": base64.b64encode(contenido.encode()).decode()}
    if sha:
        data["sha"] = sha
    r = requests.put(url, headers=headers, json=data)
    if r.status_code in [200, 201]:
        print("   ✅ resultados.js actualizado en GitHub")
        return True
    print(f"   ❌ Error al subir: {r.text}")
    return False


def main():
    print("🚀 Iniciando extractor de resultados LVBP...")
    with sync_playwright() as pw:
        browser = pw.chromium.launch(
            headless=True,
            args=['--no-sandbox', '--disable-dev-shm-usage'])
        page = browser.new_page(viewport={'width': 1920, 'height': 1080})
        print(f"📡 Abriendo {URL}...")
        page.goto(URL, wait_until='networkidle', timeout=45000)
        time.sleep(3)
        juegos, fecha_ayer = extraer_juegos_de_ayer(page)
        browser.close()

    if juegos:
        todos = juegos
        print(f"\n📊 {len(juegos)} juegos extraídos de ayer.")
    else:
        todos = [generar_tarjeta_sin_juegos(fecha_ayer)]
        print("\n😴 No hubo juegos ayer. Se genera tarjeta de descanso.")

    contenido = generar_js_resultados(todos)
    print("\n📄 Contenido generado:")
    print(contenido[:600])
    print("...")
    subir_a_github(contenido)
    print("\n✅ Extractor de resultados terminado.")


if __name__ == '__main__':
    main()
