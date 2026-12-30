// ============================================
// RENDER LÍDERES - SERIE DEL COMODÍN 2026-2027
// Lee de lideres-comodin.js
// Pinta en los mismos contenedores de estadísticas
// ============================================

import { LIDERES_COMODIN, obtenerMascota } from '../../datos/lideres-comodin.js';
import { getColor, getColorTexto } from '../utils.js';

export function renderLideresComodin() {
    const categoriasAMostrar = {
        'contenedor-jonrones': 'jonrones', 'contenedor-average': 'average', 'contenedor-impulsadas': 'impulsadas',
        'contenedor-slugging': 'slugging', 'contenedor-ops': 'ops', 'contenedor-hits': 'hits',
        'contenedor-dobles': 'dobles', 'contenedor-triples': 'triples', 'contenedor-basesRobadas': 'basesRobadas',
        'contenedor-basesPorBolas': 'basesPorBolas', 'contenedor-ponchesBateo': 'ponchesBateo', 'contenedor-efectividad': 'efectividad',
        'contenedor-victorias': 'victorias', 'contenedor-salvados': 'salvados', 'contenedor-inningsLanzados': 'inningsLanzados',
        'contenedor-ponches': 'ponchesPitching', 'contenedor-hold': 'hold', 'contenedor-whip': 'whip', 'contenedor-averageContra': 'averageContra'
    };

    for (const [idContenedor, claveCategoria] of Object.entries(categoriasAMostrar)) {
        const contenedor = document.getElementById(idContenedor);
        if (!contenedor) continue;

        const lideres = LIDERES_COMODIN[claveCategoria];
        if (!lideres || lideres.length === 0) {
            contenedor.innerHTML = '<p style="color:#666; font-size:0.8rem; text-align:center;">Sin datos</p>';
            continue;
        }

        contenedor.innerHTML = '';
        lideres.forEach(lider => {
            const rutaMascota = obtenerMascota(lider.equipo);
            let nombreLimpio = lider.nombre.replace(/\s*(?:1B|2B|3B|SS|LF|CF|RF|C|DH|P)\s*(?=\(|$)/gi, ' ').replace(/\s+/g, ' ').trim();

            const colorFondo = getColor(lider.equipo);
            const colorTexto = getColorTexto(lider.equipo);

            const item = document.createElement('div');
            item.className = 'item-lider';

            item.style.background = `linear-gradient(135deg, ${colorFondo} 0%, ${oscurecerColor(colorFondo, 20)} 100%)`;
            item.style.border = `1px solid ${colorFondo}`;
            item.style.borderLeft = `4px solid ${colorFondo}`;

            item.innerHTML = `
                <div class="posicion" style="color: ${colorTexto}">#${lider.posicion}</div>
                <img src="${rutaMascota}" alt="Mascota" class="mascota-img" onerror="this.src='mascotas/leo.jpg'">
                <div class="info-jugador">
                    <span class="nombre" style="color: ${colorTexto}" title="${nombreLimpio}">${nombreLimpio}</span>
                </div>
                <div class="valor" style="color: ${colorTexto}; background: rgba(255,255,255,0.15)">${lider.valor}</div>
            `;
            contenedor.appendChild(item);
        });
    }
}

// Función auxiliar para oscurecer un color hex (para el degradado)
function oscurecerColor(hex, porcentaje) {
    hex = hex.replace('#', '');
    const num = parseInt(hex, 16);
    const r = Math.max(0, (num >> 16) - porcentaje);
    const g = Math.max(0, ((num >> 8) & 0x00FF) - porcentaje);
    const b = Math.max(0, (num & 0x0000FF) - porcentaje);
    return `#${(r << 16 | g << 8 | b).toString(16).padStart(6, '0')}`;
}
