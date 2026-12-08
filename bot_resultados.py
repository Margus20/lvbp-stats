# ==========================================
# EXTRACTOR DE RESULTADOS LVBP (Playwright)
# Extrae resultados de la jornada y los
# guarda en js/datos/resultados.js
# Maneja: juegos normales, suspendidos,
# pospuestos, doble cartelera, extra innings,
# sin salvador, etc.
# ==========================================
import time
import re
import os
import requests
import base64
from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup

URL = "https://stats.lvbp.com/resultados.php"
MAX_DIAS_ATRAS = 10

# Mapeo de nombres de equipos a claves internas
MAPA_EQUIPOS = {
    'Tiburones': 'tiburones',
    'Bravos': 'bravos',
    'Cardenales': 'cardenales',
    'Águilas': 'aguilas',
    'Aguilas': 'aguilas',
    'Caribes': 'caribes',
    'Leones': 'leones',
    'Navegantes': 'navegantes',
    'Tigres': 'tigres',
}


def leer_fecha_actual(page):
    """Lee la fecha que muestra el encabezado de la pagina."""
    try:
        cuerpo = page.inner_text('body')
        for linea in cuerpo.splitlines():
            l = linea.strip()
            if 'de ' in l and any(m in l.lower() for m in
                ['enero','febrero','marzo','abril','mayo','junio','julio',
                 'agosto','septiembre','octubre','noviembre','diciembre']):
                return l
    except Exception:
        pass
    return ''


def contar_juegos(page):
    """Cuenta cuantos contenedores de tarjeta hay."""
    try:
        return page.locator(".p-2.border.rounded.bg-light").count()
    except Exception:
        return 0


def ir_dia_anterior(page):
    """Hace clic en la flecha izquierda para retroceder un dia."""
    try:
        selectores = [
            "button[aria-label*='anterior' i]",
            "a[aria-label*='anterior' i]",
            "button[aria-label*='prev' i]",
            "a[aria-label*='prev' i]",
            "button:has-text('<')",
            "a:has-text('<')",
            "[class*='prev']",
            "[class*='left']",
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
    except Exception:
        pass
    return False


def extraer_tarjeta(html_tarjeta):
    """
    Extrae los datos de una tarjeta de juego.
    Devuelve un diccionario con todos los campos.
    """
    soup = BeautifulSoup(html_tarjeta, 'html.parser')
    
    # Estado
    estado = 'Desconocido'
    estado_span = soup.find('span', string=re.compile(r'Finalizado|Suspendido|Pospuesto|En vivo|Postponed|Suspended', re.IGNORECASE))
    if estado_span:
        estado = estado_span.get_text(strip=True)
    
    # Inning
    innings = 9
    inning_span = soup.find('span', string=re.compile(r'Inning\s+\d+', re.IGNORECASE))
    if inning_span:
        texto = inning_span.get_text(strip=True)
        match = re.search(r'Inning\s+(\d+)', texto, re.IGNORECASE)
        if match:
            innings = int(match.group(1))
    
    # Tabla de equipos
    tabla = soup.find('table')
    if not tabla:
        return None
    
    filas = tabla.find_all('tr')
    if len(filas) < 2:
        return None
    
    # Primera fila = visitante, segunda fila = local
    def extraer_equipo(fila):
        celdas = fila.find_all('td')
        if len(celdas) < 2:
            return None, None, None, None
        nombre_td = celdas[0]
        nombre = nombre_td.get_text(strip=True)
        # Limpiar nombre (quitar espacios extras)
        nombre = re.sub(r'\s+', ' ', nombre).strip()
        r = celdas[1].get_text(strip=True) if len(celdas) > 1 else '0'
        h = celdas[2].get_text(strip=True) if len(celdas) > 2 else '0'
        e = celdas[3].get_text(strip=True) if len(celdas) > 3 else '0'
        return nombre, r, h, e
    
    visitante_nombre, visitante_r, visitante_h, visitante_e = extraer_equipo(filas[0])
    local_nombre, local_r, local_h, local_e = extraer_equipo(filas[1])
    
    if not visitante_nombre or not local_nombre:
        return None
    
    # Mapear nombres a claves
    visitante_clave = MAPA_EQUIPOS.get(visitante_nombre, visitante_nombre.lower())
    local_clave = MAPA_EQUIPOS.get(local_nombre, local_nombre.lower())
    
    # Pitchers
    pitcher_ganador = ''
    pitcher_perdedor = ''
    pitcher_salvador = ''
    
    # Buscar los divs con G:, P:, S:
    todos_divs = soup.find_all('div', class_='col-12')
    for div in todos_divs:
        texto = div.get_text(strip=True)
        if texto.startswith('G:'):
            pitcher_ganador = texto.replace('G:', '').strip()
        elif texto.startswith('P:'):
            pitcher_perdedor = texto.replace('P:', '').strip()
        elif texto.startswith('S:'):
            pitcher_salvador = texto.replace('S:', '').strip()
    
    # Determinar si está finalizado
    finalizado = estado.lower() in ['finalizado', 'finished', 'final']
    
    return {
        'fecha': '',  # Se llena después
        'visitante': visitante_clave,
        'local': local_clave,
        'scoreVisitante': visitante_r,
        'scoreLocal': local_r,
        'hitsVisitante': visitante_h,
        'hitsLocal': local_h,
        'erroresVisitante': visitante_e,
        'erroresLocal': local_e,
        'innings': innings,
        'finalizado': finalizado,
        'pitcherGanador': pitcher_ganador,
        'pitcherPerdedor': pitcher_perdedor,
        'pitcherSalvador': pitcher_salvador,
        'estado': estado.lower(),
    }


def extraer_todos_los_juegos(page, fecha):
    """Extrae todos los juegos de la jornada actual."""
    tarjetas = page.locator(".p-2.border.rounded.bg-light").all()
    juegos = []
    
    for i, tarjeta in enumerate(tarjetas):
        try:
            html = tarjeta.evaluate('el => el.outerHTML')
            juego = extraer_tarjeta(html)
            if juego:
                juego['fecha'] = fecha
                juegos.append(juego)
                print(f"   ✅ Juego {i+1}: {juego['visitante']} {juego['scoreVisitante']} - {juego['local']} {juego['scoreLocal']} ({juego['estado']}, {juego['innings']} innings)")
        except Exception as e:
            print(f"   ⚠️ Error extrayendo tarjeta {i+1}: {e}")
    
    return juegos


def generar_js_resultados(todos_los_juegos):
    """Genera el contenido del archivo resultados.js."""
    contenido = "export const RESULTADOS = [\n"
    
    for i, juego in enumerate(todos_los_juegos):
        contenido += "    {\n"
        contenido += f'        "fecha": "{juego["fecha"]}",\n'
        contenido += f'        "visitante": "{juego["visitante"]}",\n'
        contenido += f'        "local": "{juego["local"]}",\n'
        contenido += f'        "scoreVisitante": "{juego["scoreVisitante"]}",\n'
        contenido += f'        "scoreLocal": "{juego["scoreLocal"]}",\n'
        contenido += f'        "innings": "{juego["innings"]}",\n'
        contenido += f'        "finalizado": {str(juego["finalizado"]).lower()},\n'
        contenido += f'        "pitcherGanador": "{juego["pitcherGanador"]}",\n'
        contenido += f'        "pitcherPerdedor": "{juego["pitcherPerdedor"]}",\n'
        contenido += f'        "pitcherSalvador": "{juego["pitcherSalvador"]}",\n'
        contenido += f'        "estado": "{juego["estado"]}"\n'
        contenido += "    }"
        if i < len(todos_los_juegos) - 1:
            contenido += ","
        contenido += "\n"
    
    contenido += "];\n"
    return contenido


def subir_a_github(contenido):
    """Sube el archivo resultados.js a GitHub."""
    token = os.environ.get('GITHUB_TOKEN') or os.environ.get('GH_TOKEN')
    if not token:
        print("❌ No se encontró el token de GitHub")
        return False
    
    repo_owner = 'Margus20'
    repo_name = 'lvbp-stats'
    file_path = 'js/datos/resultados.js'
    
    url = f"https://api.github.com/repos/{repo_owner}/{repo_name}/contents/{file_path}"
    headers = {
        "Authorization": f"token {token}",
        "Accept": "application/vnd.github.v3+json"
    }
    
    # Leer el archivo actual para obtener el SHA
    response = requests.get(url, headers=headers)
    sha = None
    if response.status_code == 200:
        sha = response.json().get('sha')
    
    content_encoded = base64.b64encode(contenido.encode('utf-8')).decode('utf-8')
    data = {
        "message": "🤖 Actualización automática de resultados",
        "content": content_encoded,
    }
    if sha:
        data["sha"] = sha
    
    response = requests.put(url, headers=headers, json=data)
    if response.status_code in [200, 201]:
        print("   ✅ Archivo resultados.js actualizado en GitHub")
        return True
    else:
        print(f"   ❌ Error al subir: {response.text}")
        return False


def main():
    print("🚀 Iniciando extractor de resultados LVBP...")
    
    todos_los_juegos = []
    
    with sync_playwright() as pw:
        browser = pw.chromium.launch(
            headless=True,
            args=['--no-sandbox', '--disable-dev-shm-usage']
        )
        page = browser.new_page(viewport={'width': 1920, 'height': 1080})
        
        print(f"📡 Abriendo {URL}...")
        page.goto(URL, wait_until='networkidle', timeout=45000)
        time.sleep(3)
        
        # Retroceder dias hasta encontrar juegos
        for dia in range(MAX_DIAS_ATRAS):
            fecha = leer_fecha_actual(page)
            n_juegos = contar_juegos(page)
            print(f"\n🔎 Dia {dia}: fecha='{fecha}' juegos={n_juegos}")
            
            if n_juegos > 0:
                print(f"   ✅ Se encontro jornada con {n_juegos} juegos")
                juegos = extraer_todos_los_juegos(page, fecha)
                todos_los_juegos.extend(juegos)
                print(f"   📊 Total de juegos extraídos: {len(juegos)}")
                break
            
            if not ir_dia_anterior(page):
                print("   ⚠️ No se pudo retroceder mas dias")
                break
        
        browser.close()
    
    if not todos_los_juegos:
        print("\n⚠️ No se encontraron juegos en los ultimos 10 dias")
        return
    
    print(f"\n📊 Total de juegos a guardar: {len(todos_los_juegos)}")
    
    # Generar el archivo JS
    contenido = generar_js_resultados(todos_los_juegos)
    print("\n📄 Contenido generado:")
    print(contenido[:500])
    print("...")
    
    # Subir a GitHub
    print("\n📤 Subiendo a GitHub...")
    subir_a_github(contenido)
    
    print("\n✅ Extractor de resultados terminado.")


if __name__ == '__main__':
    main()
