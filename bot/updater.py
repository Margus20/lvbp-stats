# ==========================================
# UPDATER: Sube el archivo lideres.js a GitHub
# ==========================================
import os
import requests
import base64
import time
from .config import TOKEN, REPO_OWNER, REPO_NAME, FILE_PATH
from .categorias import ORDEN_CATEGORIAS


def actualizar_github(todos_los_lideres):
    """
    Toma el diccionario de líderes y lo sube a GitHub
    reemplazando el archivo js/datos/lideres.js
    """
    url = f"https://api.github.com/repos/{REPO_OWNER}/{REPO_NAME}/contents/{FILE_PATH}"
    headers = {
        "Authorization": f"token {TOKEN}",
        "Accept": "application/vnd.github.v3+json"
    }

    # Leer el archivo actual para obtener el SHA
    print(f"📤 Subiendo archivo a GitHub...")
    response = requests.get(url, headers=headers)
    if response.status_code != 200:
        print(f"   ❌ No se pudo leer el archivo: {response.text}")
        return False

    sha = response.json().get('sha')
    fecha_actual = time.strftime('%Y-%m-%d %H:%M:%S')

    # Construir el contenido del archivo JavaScript
    contenido = f"""// ============================================
// LÍDERES ESTADÍSTICOS - ACTUALIZACIÓN AUTOMÁTICA
// Actualizado: {fecha_actual}
// ============================================

export const LIDERES = {{
"""

    # Escribir cada categoría en el orden definido
    for cat in ORDEN_CATEGORIAS:
        contenido += f"    {cat}: [\n"
        if cat in todos_los_lideres:
            lideres = todos_los_lideres[cat]
            for i, lid in enumerate(lideres[:3], 1):
                contenido += f'        {{"posicion": {i}, "nombre": "{lid["nombre"]}", "equipo": "{lid["equipo"]}", "valor": "{lid["valor"]}"}}'
                if i < 3:
                    contenido += ","
                contenido += "\n"
        else:
            # Placeholder si la categoría no tiene datos
            contenido += '        {"posicion": 1, "nombre": "Por definir", "equipo": "leones", "valor": "0"},\n'
            contenido += '        {"posicion": 2, "nombre": "Por definir", "equipo": "leones", "valor": "0"},\n'
            contenido += '        {"posicion": 3, "nombre": "Por definir", "equipo": "leones", "valor": "0"}\n'
        contenido += "    ],\n"

    # Cerrar el objeto LIDERES y agregar MASCOTAS
    contenido += """};

// ============================================
// MAPA DE MASCOTAS
// ============================================
export const MASCOTAS = {
    'navegantes': 'mascotas/capi.jpg',
    'bravos': 'mascotas/bravin.jpg',
    'leones': 'mascotas/leo.jpg',
    'tiburones': 'mascotas/tibu.jpg',
    'tigres': 'mascotas/tigre.jpg',
    'cardenales': 'mascotas/guarito.jpg',
    'caribes': 'mascotas/caribito.jpg',
    'aguilas': 'mascotas/agui.jpg',
    'empate': 'img/lvbp.png'
};

// ============================================
// FUNCIÓN PARA OBTENER MASCOTA
// ============================================
export function obtenerMascota(equipo) {
    return MASCOTAS[equipo.toLowerCase()] || 'img/lvbp.png';
}
"""

    # Codificar en base64 para subir a GitHub
    content_encoded = base64.b64encode(contenido.encode('utf-8')).decode('utf-8')
    data = {
        "message": f"🤖 Actualización automática - {fecha_actual}",
        "content": content_encoded,
        "sha": sha
    }

    response = requests.put(url, headers=headers, json=data)
    if response.status_code in [200, 201]:
        print(f"   ✅ ¡Archivo actualizado en GitHub!")
        return True
    else:
        print(f"   ❌ Error al subir: {response.text}")
        return False
