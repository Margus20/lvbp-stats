# ==========================================
# FUNCIONES AUXILIARES (helpers)
# ==========================================
import re
from .config import PALABRAS_EQUIPO, PALABRAS_POSICION


def normalizar(texto):
    """Limpia un texto: mayúsculas, sin espacios raros."""
    if not texto:
        return ""
    return re.sub(r'\s+', ' ', str(texto).strip().upper())


def es_palabra_equipo(texto):
    """
    Verifica si un texto es en realidad un equipo/abreviatura/posición,
    no un jugador.
    """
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


def limpiar_nombre(nombre_raw):
    """
    Limpia el nombre crudo quitando símbolos, posición al final,
    y paréntesis. Devuelve el nombre limpio.
    """
    nombre = nombre_raw.replace('#', '').replace('*', '').strip()
    # Quitar posición al final (con o sin espacio)
    nombre = re.sub(r'\s*(?:1B|2B|3B|SS|LF|CF|RF|C|DH|P)\s*$', '', nombre).strip()
    # Quitar paréntesis (ej: "(CAR)")
    nombre = re.sub(r'\(.*?\)', '', nombre).strip()
    return nombre


def formatear_nombre(nombre_limpio):
    """Convierte 'Carlos Pérez' en 'C. Pérez'."""
    partes = nombre_limpio.split()
    if len(partes) >= 2:
        inicial = partes[0][0].upper() + "."
        resto = " ".join(partes[1:])
        return f"{inicial} {resto}"
    return nombre_limpio


def rescatar_abreviatura(nombre_raw):
    """
    Si el equipo está vacío, busca una abreviatura de 3 letras
    entre paréntesis dentro del nombre crudo (ej: 'Carlos Pérez (MAR)').
    """
    m = re.search(r'\(([A-Z]{3})\)', nombre_raw)
    if m:
        return m.group(1)
    return None


def ordenar_y_tomar_top3(jugadores, menor_es_mejor=False):
    """
    Ordena los jugadores matemáticamente y toma los 3 primeros.
    Si menor_es_mejor=True, ordena ascendente (EFE, WHIP, AVE).
    Si menor_es_mejor=False, ordena descendente (HR, H, CI).
    """
    if not jugadores:
        return []

    if menor_es_mejor:
        jugadores_ordenados = sorted(jugadores, key=lambda x: x['valor_numerico'])
    else:
        jugadores_ordenados = sorted(jugadores, key=lambda x: x['valor_numerico'], reverse=True)

    top3 = jugadores_ordenados[:3]

    for i, jugador in enumerate(top3, 1):
        jugador['posicion'] = i

    return top3


def categoria_sospechosa(top3):
    """
    Red de seguridad: detecta si una categoría salió corrupta.
    Sospechosa si está vacía, si todos los valores son 0,
    o si algún nombre es un equipo.
    """
    if not top3:
        return True

    # Si al menos uno tiene valor > 0, no es sospechosa
    if any(t['valor_numerico'] > 0 for t in top3):
        return False

    # Si todos son 0, verificar si hay nombres de equipo
    nombres_malos = any(es_palabra_equipo(t['nombre']) for t in top3)
    return nombres_malos
