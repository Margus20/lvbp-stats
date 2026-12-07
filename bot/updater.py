# ==========================================
# ACTUALIZAR GITHUB (sube el archivo de líderes)
# ==========================================
import os
import requests
import base64
import time
from .config import TOKEN, REPO_OWNER, REPO_NAME, FILE_PATH


def actualizar_github(todos_los_lideres):
    """Toma los datos limpios y los sube a GitHub reemplazando lideres.js."""
    url = f"https://api.github.com/repos/{REPO_OWNER}/{REPO_NAME}/contents/{FILE_PATH}"
    headers = {
        "Authorization": f"token {TOKEN}",
        "Accept": "application/vnd.github.v3+json"
    }

    # Leer el archivo actual para obtener el SHA
    response = requests.get(url, headers=headers)
    if response.status_code != 200:
        print(f"❌ No se pudo leer el archivo: {response.text}")
        return False

    sha = response.json().get('sha')
    fecha_actual = time.strftime('%Y-%m-%d %H:%M:%S')

    # Orden de categorías en el archivo
    orden_categorias = [
        'jonrones', 'hits', 'dobles', 'triples', 'impulsadas',
        'basesRobadas', 'basesPorBolas', 'ponchesBateo',
        'average', 'slugging', 'ops',
        'efectividad', 'victorias', 'salvados', 'inningsLanzados',
        'ponchesPitching', 'hold', 'whip', 'averageContra'
    ]

    # Construir el contenido del archivo JS
    contenido = f"""// ============================================
// LÍDERES ESTADÍSTICOS - ACTUALIZACIÓN AUTOMÁTICA
// Actualizado: {fecha_actual}
// ============================================

export const LIDERES = {{
"""

    for cat in orden_categorias:
        contenido += f"    {cat}: [\n"
        if cat in todos_los_lideres:
            lideres = todos_los_lideres[cat]
            for i, lid in enumerate(lideres[:3], 1):
                contenido += f'        {{"posicion": {i}, "nombre": "{lid["nombre"]}", "equipo": "{lid["equipo"]}", "valor": "{lid["valor"]}"}}'
                if i < 3:
                    contenido += ","
                contenido += "\n"
        else:
            contenido += '        {"posicion": 1, "nombre": "Por definir (CAR)", "equipo": "leones", "valor": "0"},\n'
            contenido += '        {"posicion": 2, "nombre": "Por definir (CAR)", "equipo": "leones", "valor": "0"},\n'
            contenido += '        {"posicion": 3, "nombre": "Por definir (CAR)", "equipo": "leones", "valor": "0"}\n'
        contenido += "    ],\n"

    contenido += """};

export const MASCOTAS = {
    'leones': 'mascotas/leo.jpg', 'navegantes': 'mascotas/capi.jpg',
    'tiburones': 'mascotas/tibu.jpg', 'tigres': 'mascotas/tigre.jpg',
    'aguilas': 'mascotas/agui.jpg', 'cardenales': 'mascotas/guarito.jpg',
    'caribes': 'mascotas/caribito.jpg', 'bravos': 'mascotas/bravin.jpg'
};

export function obtenerMascota(equipo) {
    return MASCOTAS[equipo.toLowerCase()] || 'mascotas/leo.jpg';
}
"""

    # Codificar en base64 para subir a GitHub
    content_encoded = base64.b64encode(contenido.encode('utf-8')).decode('utf-8')
    data = {
        "message": "🤖 Actualización automática (lectura por encabezado + validación de equipos)",
        "content": content_encoded,
        "sha": sha
    }

    response = requests.put(url, headers=headers, json=data)
    if response.status_code in [200, 201]:
        print("✅ ¡Archivo actualizado en GitHub!")
        return True
    else:
        print(f"❌ Error al subir: {response.text}")
        return False
