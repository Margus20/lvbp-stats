# ==========================================
# PAGINADOR: Orquesta la extracción de todas las categorías
# ==========================================
from .categorias import CATEGORIAS
from .navegador import (
    hacer_clic_en_pestana, cambiar_a_pitcheo,
    buscar_th_por_abreviatura, ordenar_columna
)
from .extractor import extraer_todos_los_jugadores
from .helpers import ordenar_y_tomar_top3, categoria_sospechosa


def obtener_todos_los_lideres(driver):
    """
    Recorre todas las categorías, ordena, extrae y devuelve
    el diccionario final con los Top 3 de cada una.
    """
    todos_los_lideres = {}
    sospechosas = []
    pestana_actual = 'Bateo'

    # 1. Empezar en la pestaña Bateo
    print("\n🏏 Iniciando en pestaña Bateo...")
    hacer_clic_en_pestana(driver, 'Bateo')

    # 2. Recorrer cada categoría definida en categorias.py
    for clave_cat, datos in CATEGORIAS.items():
        pestana = datos['pestana']
        columna = datos['columna']
        menor_es_mejor = datos['menor_es_mejor']

        print(f"\n➡️ Procesando: {clave_cat.upper()} ({columna})")

        # Cambiar de pestaña si es necesario
        if pestana != pestana_actual:
            if pestana == 'Pitcheo':
                print("⚾ Cambiando a Pitcheo...")
                cambiar_a_pitcheo(driver)
            else:
                hacer_clic_en_pestana(driver, pestana)
            pestana_actual = pestana

        # Buscar la columna y su índice
        th, idx_valor = buscar_th_por_abreviatura(driver, columna)
        if th is None:
            print(f"   ❌ No se encontró columna '{columna}'. Saltando.")
            continue

        # Ordenar la columna (con reintentos automáticos)
        if not ordenar_columna(driver, columna, menor_es_mejor):
            print(f"   ⚠️ No se pudo ordenar '{columna}'. Usando datos tal cual.")

        # Extraer jugadores de TODAS las páginas (paginación)
        jugadores = extraer_todos_los_jugadores(driver, idx_valor, clave_cat)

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
