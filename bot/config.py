# ==========================================
# CONFIGURACIÓN DEL BOT LVBP
# ==========================================
import os

# Token de GitHub (viene de las variables de entorno)
TOKEN = os.environ.get('GITHUB_TOKEN') or os.environ.get('GH_TOKEN')

# Datos del repositorio
REPO_OWNER = 'Margus20'
REPO_NAME = 'lvbp-stats'
FILE_PATH = 'js/datos/lideres.js'
URL_LVBP = 'https://stats.lvbp.com/lideres.php'

# ==========================================
# MAPA DE EQUIPOS
# ==========================================
# Cada entrada traduce un nombre de la página web
# a la clave interna y la abreviación de 3 letras.
# La clave interna debe coincidir con la clave del
# diccionario MASCOTAS en updater.py.

MAPA_EQUIPOS = {
    # Navegantes del Magallanes
    'Navegantes del Magallanes': {'clave': 'navegantes', 'abrev': 'MAG'},
    'Navegantes':                {'clave': 'navegantes', 'abrev': 'MAG'},
    'Magallanes':                {'clave': 'navegantes', 'abrev': 'MAG'},

    # Bravos de Margarita
    'Bravos de Margarita': {'clave': 'bravos', 'abrev': 'MAR'},
    'Bravos':              {'clave': 'bravos', 'abrev': 'MAR'},
    'Margarita':           {'clave': 'bravos', 'abrev': 'MAR'},

    # Leones del Caracas
    'Leones del Caracas': {'clave': 'leones', 'abrev': 'CAR'},
    'Leones':             {'clave': 'leones', 'abrev': 'CAR'},
    'Caracas':            {'clave': 'leones', 'abrev': 'CAR'},

    # Tiburones de La Guaira
    'Tiburones de La Guaira': {'clave': 'tiburones', 'abrev': 'LAG'},
    'Tiburones':              {'clave': 'tiburones', 'abrev': 'LAG'},
    'La Guaira':              {'clave': 'tiburones', 'abrev': 'LAG'},

    # Tigres de Aragua
    'Tigres de Aragua': {'clave': 'tigres', 'abrev': 'ARA'},
    'Tigres':           {'clave': 'tigres', 'abrev': 'ARA'},
    'Aragua':           {'clave': 'tigres', 'abrev': 'ARA'},

    # Cardenales de Lara
    'Cardenales de Lara': {'clave': 'cardenales', 'abrev': 'LAR'},
    'Cardenales':         {'clave': 'cardenales', 'abrev': 'LAR'},
    'Lara':               {'clave': 'cardenales', 'abrev': 'LAR'},

    # Caribes de Anzoátegui
    'Caribes de Anzoátegui': {'clave': 'caribes', 'abrev': 'ANZ'},
    'Caribes de Anzoategui': {'clave': 'caribes', 'abrev': 'ANZ'},
    'Caribes':               {'clave': 'caribes', 'abrev': 'ANZ'},
    'Anzoátegui':            {'clave': 'caribes', 'abrev': 'ANZ'},
    'Anzoategui':            {'clave': 'caribes', 'abrev': 'ANZ'},

    # Águilas del Zulia
    'Águilas del Zulia': {'clave': 'aguilas', 'abrev': 'ZUL'},
    'Aguilas del Zulia': {'clave': 'aguilas', 'abrev': 'ZUL'},
    'Águilas':           {'clave': 'aguilas', 'abrev': 'ZUL'},
    'Aguilas':           {'clave': 'aguilas', 'abrev': 'ZUL'},
    'Zulia':             {'clave': 'aguilas', 'abrev': 'ZUL'},
}

# ==========================================
# LISTAS NEGRAS (para validar nombres)
# ==========================================

# Palabras que NUNCA son nombre de jugador
PALABRAS_EQUIPO = {
    'NAVEGANTES', 'MAGALLANES', 'BRAVOS', 'MARGARITA',
    'LEONES', 'CARACAS', 'TIBURONES', 'GUAIRA', 'LA GUAIRA',
    'TIGRES', 'ARAGUA', 'CARDENALES', 'LARA',
    'CARIBES', 'ANZOATEGUI', 'ANZOÁTEGUI',
    'AGUILAS', 'ÁGUILAS', 'ZULIA',
    'MAG', 'MAR', 'CAR', 'LAG', 'ARA', 'LAR', 'ANZ', 'ZUL'
}

# Palabras de posición en el campo
PALABRAS_POSICION = {
    'LF', 'CF', 'RF', 'SS', '1B', '2B', '3B', 'DH', 'C', 'P',
    'OF', 'IF', 'SPR'
}
