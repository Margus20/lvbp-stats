# ==========================================
# DIAGNOSTICO DE RESULTADOS LVBP (Playwright)
# Retrocede dias hasta encontrar juegos.
# ==========================================
import time
from playwright.sync_api import sync_playwright

URL = "https://stats.lvbp.com/resultados.php"
MAX_DIAS_ATRAS = 10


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
    """Cuenta cuantos botones BOXSCORE hay en la pagina."""
    try:
        return page.locator("text=BOXSCORE").count()
    except Exception:
        return 0


def ir_dia_anterior(page):
    """Hace clic en la flecha izquierda para retroceder un dia."""
    try:
        # Buscar la flecha izquierda. En la captura se ve como < o un boton
        # con aria-label o texto "Anterior". Probamos varias estrategias.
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


def extraer_tarjetas(page):
    """Extrae el texto de todas las tarjetas de juego."""
    try:
        tarjetas = page.evaluate("""() => {
            const botones = Array.from(document.querySelectorAll('*'))
                .filter(el => el.children.length === 0 &&
                              el.textContent.trim().toUpperCase() === 'BOXSCORE');
            return botones.map(btn => {
                let cont = btn;
                for (let i = 0; i < 6; i++) {
                    if (cont.parentElement &&
                        cont.parentElement.textContent.includes('Inning')) {
                        cont = cont.parentElement;
                    } else {
                        break;
                    }
                }
                return cont.innerText;
            });
        }""")
        return tarjetas
    except Exception:
        return []


def main():
    print("🔬 Iniciando diagnostico con retroceso de dias...")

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
        fecha_encontrada = ''
        tarjetas_encontradas = []

        for dia in range(MAX_DIAS_ATRAS):
            fecha = leer_fecha_actual(page)
            n_juegos = contar_juegos(page)
            print(f"\n🔎 Dia {dia}: fecha='{fecha}' juegos={n_juegos}")

            if n_juegos > 0:
                fecha_encontrada = fecha
                tarjetas_encontradas = extraer_tarjetas(page)
                print(f"   ✅ Se encontro jornada con {n_juegos} juegos")
                break

            # Intentar retroceder
            if not ir_dia_anterior(page):
                print("   ⚠️ No se pudo retroceder mas dias")
                break

        # Reportar el resultado
        print(f"\n📅 Fecha con juegos: '{fecha_encontrada}'")
        print(f"⚾ Total de tarjetas: {len(tarjetas_encontradas)}")

        for i, tarjeta in enumerate(tarjetas_encontradas, 1):
            print(f"\n--- TARJETA {i} ---")
            print(tarjeta)
            print("-------------------")

        browser.close()

    print("\n✅ Diagnostico terminado.")


if __name__ == '__main__':
    main()
