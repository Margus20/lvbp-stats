# ==========================================
# BOT LVBP - ARCHIVO PRINCIPAL (EJECUTABLE)
# ==========================================
import time
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from bot.config import TOKEN, URL_LVBP, ESTADISTICAS_BATEO, ESTADISTICAS_PITCHEO
from bot.scraper_acciones import cambiar_a_pitcheo, hacer_clic_en_pestania, hacer_clic_en_columna
from bot.scraper_extraer import extraer_TODOS_los_jugadores
from bot.helpers import ordenar_y_tomar_top3, categoria_sospechosa
from bot.updater import actualizar_github

def main():
    print("🚀 Iniciando Bot LVBP Modular...")
    if not TOKEN:
        print("❌ ERROR: No se encontró el token.")
        return

    chrome_options = Options()
    chrome_options.add_argument("--headless")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--window-size=1920,1080")

    try:
        driver = webdriver.Chrome(options=chrome_options)
        driver.get(URL_LVBP)
        WebDriverWait(driver, 15).until(EC.presence_of_element_located((By.TAG_NAME, "table")))
        time.sleep(2)

        todos_los_lideres = {}
        sospechosas = []

        # 1️⃣ BATEO
        print("\n=== 🏏 BATEO ===")
        if hacer_clic_en_pestania(driver, "Bateo"):
            for cat, abr in ESTADISTICAS_BATEO.items():
                print(f"  → {cat.upper()} ({abr})")
                texto_col = hacer_clic_en_columna(driver, abr, cat)
                if texto_col:
                    jugadores = extraer_TODOS_los_jugadores(driver, texto_col, cat)
                    top3 = ordenar_y_tomar_top3(jugadores, cat)
                    if top3:
                        if categoria_sospechosa(cat, top3):
                            print(f"     ⚠️ SOSPECHOSA: {cat}")
                            sospechosas.append(cat)
                        else:
                            todos_los_lideres[cat] = top3
                            print(f"     ✅ #{top3[0]['posicion']} {top3[0]['nombre']} ({top3[0]['valor']})")
                time.sleep(0.5)

        # 2️⃣ PITCHEO
        print("\n=== ⚾ PITCHEO ===")
        if cambiar_a_pitcheo(driver):
            hacer_clic_en_pestania(driver, "Pitcheo")
            for cat, abr in ESTADISTICAS_PITCHEO.items():
                print(f"  → {cat.upper()} ({abr})")
                texto_col = hacer_clic_en_columna(driver, abr, cat)
                if texto_col:
                    jugadores = extraer_TODOS_los_jugadores(driver, texto_col, cat)
                    top3 = ordenar_y_tomar_top3(jugadores, cat)
                    if top3:
                        if categoria_sospechosa(cat, top3):
                            print(f"     ⚠️ SOSPECHOSA: {cat}")
                            sospechosas.append(cat)
                        else:
                            todos_los_lideres[cat] = top3
                            print(f"     ✅ #{top3[0]['posicion']} {top3[0]['nombre']} ({top3[0]['valor']})")
                time.sleep(0.5)

        driver.quit()

        # 3️⃣ GUARDAR EN GITHUB
        if sospechosas and len(sospechosas) > 4:
            print(f"\n🛑 ABORTADO: Demasiadas categorías sospechosas ({len(sospechosas)}). No se sobrescribe.")
        elif len(todos_los_lideres) > 0:
            print(f"\n📊 Éxito: {len(todos_los_lideres)} categorías limpias.")
            if sospechosas: print(f"   ⚠️ Omitidas: {sospechosas}")
            actualizar_github(todos_los_lideres)
        else:
            print("⚠️ No se extrajeron datos.")

    except Exception as e:
        print(f"❌ Error fatal: {e}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    main()
