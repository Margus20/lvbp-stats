# ==========================================
# DEFINICIÓN DE CATEGORÍAS A EXTRAER
# ==========================================
# Cada categoría tiene:
#   pestana: en qué pestaña está (Bateo o Pitcheo)
#   columna: abreviatura del encabezado a ordenar
#   menor_es_mejor: True si el líder es el valor más bajo

CATEGORIAS = {
    # 🏏 BATEO (11 categorías)
    'jonrones':        {'pestana': 'Bateo',   'columna': 'HR',   'menor_es_mejor': False},
    'hits':            {'pestana': 'Bateo',   'columna': 'H',    'menor_es_mejor': False},
    'dobles':          {'pestana': 'Bateo',   'columna': '2B',   'menor_es_mejor': False},
    'triples':         {'pestana': 'Bateo',   'columna': '3B',   'menor_es_mejor': False},
    'impulsadas':      {'pestana': 'Bateo',   'columna': 'CI',   'menor_es_mejor': False},
    'basesRobadas':    {'pestana': 'Bateo',   'columna': 'BR',   'menor_es_mejor': False},
    'basesPorBolas':   {'pestana': 'Bateo',   'columna': 'BB',   'menor_es_mejor': False},
    'ponchesBateo':    {'pestana': 'Bateo',   'columna': 'K',    'menor_es_mejor': False},
    'average':         {'pestana': 'Bateo',   'columna': 'AVE',  'menor_es_mejor': False},
    'slugging':        {'pestana': 'Bateo',   'columna': 'SLG',  'menor_es_mejor': False},
    'ops':             {'pestana': 'Bateo',   'columna': 'OPS',  'menor_es_mejor': False},

    # ⚾ PITCHEO (8 categorías)
    'efectividad':     {'pestana': 'Pitcheo', 'columna': 'EFE',  'menor_es_mejor': True},
    'victorias':       {'pestana': 'Pitcheo', 'columna': 'G',    'menor_es_mejor': False},
    'salvados':        {'pestana': 'Pitcheo', 'columna': 'SV',   'menor_es_mejor': False},
    'inningsLanzados': {'pestana': 'Pitcheo', 'columna': 'IP',   'menor_es_mejor': False},
    'ponchesPitching': {'pestana': 'Pitcheo', 'columna': 'K',    'menor_es_mejor': False},
    'hold':            {'pestana': 'Pitcheo', 'columna': 'HLD',  'menor_es_mejor': False},
    'whip':            {'pestana': 'Pitcheo', 'columna': 'WHIP', 'menor_es_mejor': True},
    'averageContra':   {'pestana': 'Pitcheo', 'columna': 'AVE',  'menor_es_mejor': True},
}

# Orden en que se escriben en el archivo lideres.js
ORDEN_CATEGORIAS = [
    'jonrones', 'hits', 'dobles', 'triples', 'impulsadas',
    'basesRobadas', 'basesPorBolas', 'ponchesBateo',
    'average', 'slugging', 'ops',
    'efectividad', 'victorias', 'salvados', 'inningsLanzados',
    'ponchesPitching', 'hold', 'whip', 'averageContra'
]

# Categorías que están en la pestaña Pitcheo (para saber cuándo cambiar de pestaña)
CATEGORIAS_PITCHEO = [k for k, v in CATEGORIAS.items() if v['pestana'] == 'Pitcheo']
CATEGORIAS_BATEO = [k for k, v in CATEGORIAS.items() if v['pestana'] == 'Bateo']
