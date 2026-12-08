# ==========================================
# BOT LVBP - ARCHIVO PRINCIPAL (Playwright)
# ==========================================
from bot.config import TOKEN, URL_LVBP
from bot.navegador import iniciar_driver, abrir_pagina, cerrar_driver
from bot.paginador import obtener_todos_los_lideres
from bot.updater import actualizar_github


def main():
    print("🚀 Iniciando Bot LVBP Modular (Playwright)...")
    if not TOKEN:
        print("❌ ERROR: No se encontró el token de GitHub.")
        return

    # 1. Iniciar navegador (Playwright) y abrir la página
    page = iniciar_driver()
    try:
        abrir_pagina(page, URL_LVBP)

        # 2. Orquestar la extracción de todas las categorías
        # (cada categoría recarga la página para evitar estado sucio)
        print("\n📊 Extrayendo líderes de todas las categorías...")
        lideres, sospechosas = obtener_todos_los_lideres(page)

        # 3. Mostrar resumen
        print(f"\n📈 Resumen: {len(lideres)} categorías exitosas.")
        if sospechosas:
            print(f"⚠️ Categorías omitidas (datos sospechosos): {sospechosas}")

        # 4. Subir a GitHub si hay datos válidos
        if len(lideres) > 0:
            actualizar_github(lideres)
        else:
            print("⚠️ No se extrajeron datos válidos. No se actualizó GitHub.")

    except Exception as e:
        print(f"❌ Error fatal: {e}")
        import traceback
        traceback.print_exc()
    finally:
        # 5. Cerrar navegador siempre
        cerrar_driver(page)


if __name__ == '__main__':
    main()
