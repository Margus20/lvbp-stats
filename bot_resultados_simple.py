# ==========================================
# DIAGNOSTICO DE RESULTADOS LVBP (Playwright)
# No sube nada, solo explora y reporta.
# Maneja: juegos normales, suspendidos, pospuestos,
# doble cartelera, extra innings, en vivo, etc.
# ==========================================
import time
from playwright.sync_api import sync_playwright

URL = "https://stats.lvbp.com/resultados.php"


def main():
    print("🔬 Iniciando diagnostico de resultados...")

    respuestas_json = []

    with sync_playwright() as pw:
        browser = pw.chromium.launch(
            headless=True,
            args=['--no-sandbox', '--disable-dev-shm-usage']
        )
        page = browser.new_page(viewport={'width': 1920, 'height': 1080})

        # Escuchamos las respuestas de red para detectar una API JSON oculta
        def on_response(resp):
            try:
                ct = resp.headers.get('content-type', '')
                if 'json' in ct.lower():
                    respuestas_json.append(resp.url)
            except Exception:
                pass

        page.on('response', on_response)

        print(f"📡 Abriendo {URL}...")
        page.goto(URL, wait_until='networkidle', timeout=45000)
        time.sleep(4)  # margen extra por si hay cargas tardias

        # 1) Fecha visible en el encabezado
        try:
            cuerpo = page.inner_text('body')
            linea_fecha = ''
            for linea in cuerpo.splitlines():
                l = linea.strip()
                if 'de ' in l and any(m in l.lower() for m in
                    ['enero','febrero','marzo','abril','mayo','junio','julio',
                     'agosto','septiembre','octubre','noviembre','diciembre']):
                    linea_fecha = l
                    break
            print(f"\n📅 Fecha que muestra la pagina: '{linea_fecha}'")
        except Exception as e:
            print(f"   (no pude leer la fecha: {e})")

        # 2) Cuantos juegos hay (cada juego tiene un boton BOXSCORE)
        try:
            n_juegos = page.locator("text=BOXSCORE").count()
            print(f"⚾ Juegos detectados en la jornada: {n_juegos}")
            if n_juegos > 4:
                print(f"   ⚠️ Mas de 4 juegos: posible doble cartelera")
        except Exception as e:
            print(f"   (no pude contar juegos: {e})")

        # 3) Texto completo de TODAS las tarjetas de juego
        print("\n🃏 Estructura de las tarjetas (texto):")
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
            for i, tarjeta in enumerate(tarjetas, 1):
                print(f"\n--- TARJETA {i} ---")
                print(tarjeta)
                print("-------------------")
        except Exception as e:
            print(f"   (no pude leer las tarjetas: {e})")

        # 4) URLs JSON capturadas (posible API limpia)
        print(f"\n🔗 Respuestas JSON interceptadas: {len(respuestas_json)}")
        for u in respuestas_json[:15]:
            print(f"   {u}")

        browser.close()

    print("\n✅ Diagnostico terminado.")


if __name__ == '__main__':
    main()
