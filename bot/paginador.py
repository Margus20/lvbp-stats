# ==========================================
# PAGINADOR: Orquesta la extracción de todas las categorías
# ==========================================
from .categorias import CATEGORIAS
from .navegador import (
    hacer_clic_en_pestana, cambiar_a_pitcheo,
    buscar_th_por_abreviatura, ordenar_columna, abrir_pagina
)
from .extractor import extraer_todos_los_jugadores
from .helpers import ordenar_y_tomar_top3, categoria_sospechosa
from .config import URL_LVBP

# 🆕 Respaldo manual de picheo (la página oficial está congelada).
# Si el archivo no existe, el bot cae al scrapeo normal sin romperse.
try:
    from .picheo_manual import RESPALDO_PITCHEO
except ImportError:
    RESPALDO_PITCHEO = {}
    print("⚠️ No se encontró picheo_manual.py; el picheo se tomará de la página.")


def obtener_todos_los_lideres(page):
    """
    Recorre todas las categorías, ordena, extrae y devuelve
    el diccionario final con los Top 3 de cada una.
    🆕 El picheo se toma del respaldo manual (picheo_manual.py).
    🆕 El bateo se scrapea igual que siempre, sin cambios.
    """
    todos_los_lideres = {}
    sospechosas = []

    # 1. Recorrer cada categoría definida en categorias.py
    for clave_cat, datos in CATEGORIAS.items():
        pestana = datos['pestana']
        columna = datos['columna']
        menor_es_mejor = datos['menor_es_mejor']

        print(f"\n➡️ Procesando: {clave_cat.upper()} ({columna})")

        # 🆕 ATAJA DE PITCHEO: si es picheo y existe en el respaldo,
        # lo usamos directo y NO scrapeamos (ahorra recargas y clics).
        if pestana == 'Pitcheo' and clave_cat in RESPALDO_PITCHEO:
            top3 = RESPALDO_PITCHEO[clave_cat]
            todos_los_lideres[clave_cat] = top3
            print(f"   📌 Usando respaldo manual de picheo")
            if top3:
                print(f"   ✅ #{top3[0]['posicion']} {top3[0]['nombre']} ({top3[0]['valor']})")
            continue

        # 🆕 Recargar la página para empezar limpio
        print(f"   🔄 Recargando página...")
        abrir_pagina(page, URL_LVBP)

        # Cambiar a la pestaña correcta
        if pestana == 'Pitcheo':
            print("   ⚾ Cambiando a Pitcheo...")
            cambiar_a_pitcheo(page)
        else:
            hacer_clic_en_pestana(page, 'Bateo')

        # Buscar la columna y su índice
        th, idx_valor = buscar_th_por_abreviatura(page, columna)
        if th is None:
            print(f"   ❌ No se encontró columna '{columna}'. Saltando.")
            continue

        # Ordenar la columna (con reintentos automáticos)
        if not ordenar_columna(page, columna, menor_es_mejor):
            print(f"   ⚠️ No se pudo ordenar '{columna}'. Usando datos tal cual.")

        # 🆕 Extraer jugadores de TODAS las páginas (siempre, ordenado o no)
        jugadores = extraer_todos_los_jugadores(page, idx_valor, clave_cat)

        # Tomar el Top 3 ordenado matemáticamente
        top3 = ordenar_y_tomar_top3(jugadores, menor_es_mejor)

        # Validar con la red de seguridad
        if categoria_sospechosa(top3):
            print(f"   ⚠️ SOSPECHOSA: {clave_cat} (se omitirá)")
            sospechosas.append(clave_cat)
        else:
            todos_los_lideres[clave_cat] = top3
            if top3:
                print(f"   ✅ #{top3[0]['posicion']} {top3[0]['nombre']} ({top3[0]['valor']})")

    return todos_los_lideres, sospechosas
