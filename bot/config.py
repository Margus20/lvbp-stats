# ==========================================
# CONFIGURACIÓN DEL BOT LVBP
# ==========================================
import os

TOKEN = os.environ.get('GITHUB_TOKEN') or os.environ.get('GH_TOKEN')

REPO_OWNER = 'Margus20'
REPO_NAME = 'lvbp-stats'
FILE_PATH = 'js/datos/lideres.js'
URL_LVBP = 'https://stats.lvbp.com/lideres.php'

# Traductor de equipos
MAPA_EQUIPOS = {
    'Tigres de Aragua': {'clave': 'tigres', 'abrev': 'ARA'},
    'Tigres': {'clave': 'tigres', 'abrev': 'ARA'},
    'Leones del Caracas': {'clave': 'leones', 'abrev': 'CAR'},
    'Leones': {'clave': 'leones', 'abrev': 'CAR'},
    'Navegantes del Magallanes': {'clave': 'navegantes', 'abrev': 'MAG'},
    'Magallanes': {'clave': 'navegantes', 'abrev': 'MAG'},
    'Cardenales de Lara': {'clave': 'cardenales', 'abrev': 'LAR'},
    'Cardenales': {'clave': 'cardenales', 'abrev': 'LAR'},
    'Bravos de Margarita': {'clave': 'bravos', 'abrev': 'MAR'},
    'Bravos': {'clave': 'bravos', 'abrev': 'MAR'},
    'Tiburones de La Guaira': {'clave': 'tiburones', 'abrev': 'LAG'},
    'Tiburones': {'clave': 'tiburones', 'abrev': 'LAG'},
    'Caribes de Anzoátegui': {'clave': 'caribes', 'abrev': 'ANZ'},
    'Caribes': {'clave': 'caribes', 'abrev': 'ANZ'},
    'Águilas del Zulia': {'clave': 'aguilas', 'abrev': 'ZUL'},
    'Águilas': {'clave': 'aguilas', 'abrev': 'ZUL'},
    'Zulia': {'clave': 'aguilas', 'abrev': 'ZUL'}
}

# Palabras que NUNCA son nombre de jugador (son equipos/abreviaturas)
PALABRAS_EQUIPO = {
    'TIGRES', 'LEONES', 'NAVEGANTES', 'MAGALLANES', 'CARDENALES',
    'BRAVOS', 'TIBURONES', 'CARIBES', 'AGUILAS', 'ZULIA',
    'ARAGUA', 'CARACAS', 'MARGARITA', 'GUAIRA', 'ANZOATEGUI',
    'ANZOÁTEGUI', 'LARA',
    'ARA', 'CAR', 'MAG', 'LAR', 'MAR', 'LAG', 'ANZ', 'ZUL'
}

# Palabras de posición en el campo que tampoco son nombre
PALABRAS_POSICION = {
    'LF', 'CF', 'RF', 'SS', '1B', '2B', '3B', 'DH', 'C', 'P', 'OF', 'IF', 'SPR'
}

# BATEO (11 categorías)
ESTADISTICAS_BATEO = {
    'jonrones': 'HR',
    'hits': 'H',
    'dobles': '2B',
    'triples': '3B',
    'impulsadas': 'CI',
    'basesRobadas': 'BR',
    'basesPorBolas': 'BB',
    'ponchesBateo': 'K',
    'average': 'AVE',
    'slugging': 'SLG',
    'ops': 'OPS'
}

# PITCHEO (8 categorías)
ESTADISTICAS_PITCHEO = {
    'efectividad': 'EFE',
    'victorias': 'G',
    'salvados': 'SV',
    'inningsLanzados': 'IP',
    'ponchesPitching': 'K',
    'hold': 'HLD',
    'whip': 'WHIP',
    'averageContra': 'AVE'
}

# Estadísticas donde "menor es mejor"
ESTADISTICAS_MENOR_ES_MEJOR = ['efectividad', 'whip', 'averageContra']

# Texto de encabezado que indica la columna de JUGADOR y de EQUIPO
CABECERA_JUGADOR = ['JUGADOR', 'PLAYER', 'NOMBRE', 'NAME']
CABECERA_EQUIPO = ['EQUIPO', 'TEAM', 'ABREV', 'ABREVIATURA', 'ABREVIATURA EQUIPO', 'ESCUDRO']
