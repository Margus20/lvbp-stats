# ==========================================
# FUNCIONES AUXILIARES (helpers)
# ==========================================
import re
from .config import PALABRAS_EQUIPO, PALABRAS_POSICION, ESTADISTICAS_MENOR_ES_MEJOR


def normalizar(texto):
    """Limpia un texto: mayúsculas, sin espacios raros."""
    if not texto:
        return ""
    return re.sub(r'\s+', ' ', str(texto).strip().upper())


def es_palabra_equipo(texto):
    """Verifica si un texto es en realidad un equipo/abreviatura/posición, no un jugador."""
    t = normalizar(texto)
    # Quitamos el "(CAR)" del final si existe
    t_sin_abrev = re.sub(r'\(.*?\)', '', t).strip()
    tokens = t_sin_abrev.replace('.', ' ').split()
    for tok in tokens:
        if tok in PALABRAS_EQUIPO or tok in PALABRAS_POSICION:
            return True
    # Si el texto completo es una abreviatura de equipo
    if t in PALABRAS_EQUIPO:
        return True
    return False


def ordenar_y_tomar_top3(jugadores, categoria):
    """Ordena los jugadores matemáticamente y toma los 3 primeros."""
    if not jugadores:
        return []

    menor_es_mejor = categoria in ESTADISTICAS_MENOR_ES_MEJOR

    if menor_es_mejor:
        # Ascendente (menor primero): EFE, WHIP, AVE
        jugadores_ordenados = sorted(jugadores, key=lambda x: x['valor_numerico'])
    else:
        # Descendente (mayor primero): HR, H, CI, etc.
        jugadores_ordenados = sorted(jugadores, key=lambda x: x['valor_numerico'], reverse=True)

    top3 = jugadores_ordenados[:3]

    for i, jugador in enumerate(top3, 1):
        jugador['posicion'] = i

    return top3


def categoria_sospechosa(nombre, top3):
    """
    Red de seguridad: detecta si una categoría salió corrupta.
    Solo marca como sospechosa si TODOS los valores son 0 Y hay nombres de equipo.
    Si al menos uno tiene valor > 0, la categoría es válida.
    """
    if not top3:
        return True
    
    # Si al menos uno tiene valor > 0, no es sospechosa
    if any(t['valor_numerico'] > 0 for t in top3):
        return False
    
    # Si todos son 0, verificar si hay nombres de equipo
    nombres_malos = any(es_palabra_equipo(t['nombre']) for t in top3)
    return nombres_malos
