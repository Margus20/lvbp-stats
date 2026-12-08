# ==========================================
# DIAGNOSTICO PROFUNDO DE RESULTADOS LVBP
# Muestra HTML crudo y múltiples estrategias
# ==========================================
import time
import re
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


def main():
    print("🔬 Iniciando diagnostico profundo de resultados...")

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
                break

            if not ir_dia_anterior(page):
                print("   ⚠️ No se pudo retroceder mas dias")
                break

        if n_juegos == 0:
            print("\n❌ No se encontraron juegos en los ultimos 10 dias")
            browser.close()
            return

        # ==========================================
        # DIAGNOSTICO PROFUNDO DE LA PRIMERA TARJETA
        # ==========================================
        print("\n" + "="*70)
        print("🔍 DIAGNOSTICO PROFUNDO DE LA PRIMERA TARJETA")
        print("="*70)

        # 1) HTML crudo del boton BOXSCORE y sus padres
        print("\n📄 ESTRATEGIA 1: HTML del boton BOXSCORE y 5 niveles de padres")
        try:
            html_info = page.evaluate("""() => {
                const btn = Array.from(document.querySelectorAll('*'))
                    .find(el => el.children.length === 0 &&
                               el.textContent.trim().toUpperCase() === 'BOXSCORE');
                if (!btn) return 'NO SE HALLO BOTON BOXSCORE';
                
                let resultado = '=== BOTON BOXSCORE ===\\n';
                resultado += btn.outerHTML + '\\n\\n';
                
                let cont = btn;
                for (let i = 1; i <= 5; i++) {
                    if (cont.parentElement) {
                        cont = cont.parentElement;
                        resultado += `=== PADRE NIVEL ${i} ===\\n`;
                        resultado += cont.outerHTML.substring(0, 2000) + '\\n\\n';
                    }
                }
                return resultado;
            }""")
            print(html_info[:3000])  # Limitar a 3000 caracteres
        except Exception as e:
            print(f"   Error: {e}")

        # 2) Texto completo de toda la tarjeta (subiendo hasta encontrar "Inning")
        print("\n📄 ESTRATEGIA 2: Texto completo subiendo hasta 'Inning'")
        try:
            texto_tarjeta = page.evaluate("""() => {
                const btn = Array.from(document.querySelectorAll('*'))
                    .find(el => el.children.length === 0 &&
                               el.textContent.trim().toUpperCase() === 'BOXSCORE');
                if (!btn) return 'NO SE HALLO BOTON BOXSCORE';
                
                let cont = btn;
                for (let i = 0; i < 10; i++) {
                    if (cont.parentElement &&
                        cont.parentElement.textContent.includes('Inning')) {
                        cont = cont.parentElement;
                    } else {
                        break;
                    }
                }
                return cont.innerText;
            }""")
            print(texto_tarjeta)
        except Exception as e:
            print(f"   Error: {e}")

        # 3) Buscar contenedores con clase "card" o "game" cerca del BOXSCORE
        print("\n📄 ESTRATEGIA 3: Buscar contenedores con clase 'card' o 'game'")
        try:
            contenedores = page.evaluate("""() => {
                const btn = Array.from(document.querySelectorAll('*'))
                    .find(el => el.children.length === 0 &&
                               el.textContent.trim().toUpperCase() === 'BOXSCORE');
                if (!btn) return 'NO SE HALLO BOTON BOXSCORE';
                
                let cont = btn;
                for (let i = 0; i < 15; i++) {
                    if (!cont.parentElement) break;
                    cont = cont.parentElement;
                    const clases = cont.className || '';
                    if (typeof clases === 'string' &&
                        (clases.toLowerCase().includes('card') ||
                         clases.toLowerCase().includes('game') ||
                         clases.toLowerCase().includes('match') ||
                         clases.toLowerCase().includes('score'))) {
                        return {
                            clase: clases,
                            texto: cont.innerText,
                            html: cont.outerHTML.substring(0, 3000)
                        };
                    }
                }
                return 'NO SE ENCONTRO CONTENEDOR CON CLASE RELEVANTE';
            }""")
            if isinstance(contenedores, dict):
                print(f"Clase encontrada: {contenedores.get('clase', 'N/A')}")
                print(f"\nTexto:\n{contenedores.get('texto', 'N/A')}")
                print(f"\nHTML (primeros 3000 chars):\n{contenedores.get('html', 'N/A')}")
            else:
                print(contenedores)
        except Exception as e:
            print(f"   Error: {e}")

        # 4) Extraer todos los textos visibles de la pagina que parezcan datos de juego
        print("\n📄 ESTRATEGIA 4: Todos los textos que parezcan datos de juego")
        try:
            textos_juego = page.evaluate("""() => {
                const body = document.body.innerText;
                const lineas = body.split('\\n');
                const relevantes = [];
                
                const patrones = [
                    /\\d+\\s+\\d+\\s+\\d+/,  # Marcadores tipo "3 5 1"
                    /Inning\\s+\\d+/,         # "Inning 9"
                    /Finalizado|Suspendido|Pospuesto|En vivo/i,
                    /^[A-Z][a-z]+\\s+[A-Z][a-z]+$/,  # Nombres propios
                    /G:|P:|S:/,               # Pitchers ganadores/perdedores/salvadores
                ];
                
                for (const linea of lineas) {
                    const l = linea.trim();
                    if (l.length > 0 && l.length < 100) {
                        for (const patron of patrones) {
                            if (patron.test(l)) {
                                relevantes.push(l);
                                break;
                            }
                        }
                    }
                }
                return relevantes;
            }""")
            for texto in textos_juego[:50]:  # Limitar a 50 líneas
                print(f"   {texto}")
        except Exception as e:
            print(f"   Error: {e}")

        browser.close()

    print("\n✅ Diagnostico profundo terminado.")


if __name__ == '__main__':
    main()
