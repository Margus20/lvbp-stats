// ============================================
// FUNCIONES AUXILIARES (UTILIDADES)
// ============================================

import { EQUIPOS } from '../datos/equipos.js';

// 🆕 Quita tildes y pasa a minúsculas para comparar sin acentos
function sinAcentos(texto) {
    if (!texto) return '';
    return texto
        .toLowerCase()
        .normalize('NFD')
        .replace(/[\u0300-\u036f]/g, '')
        .trim();
}

export function getEquipo(nombre) {
    const lower = nombre.toLowerCase().trim();
    if (lower.includes('navegantes') || lower.includes('magallanes')) {
        return EQUIPOS.find(e => e.abrev === 'MAG');
    }

    // 🆕 Normalizamos el nombre que buscamos para ignorar tildes
    const buscado = sinAcentos(nombre);

    return EQUIPOS.find(e => {
        const nombreEq = sinAcentos(e.nombre);
        const cortoEq = sinAcentos(e.nombreCorto);
        return nombreEq === buscado
            || cortoEq === buscado
            || buscado.includes(cortoEq)
            || cortoEq.includes(buscado);
    });
}

export function getLogo(nombre) { 
    const eq = getEquipo(nombre); 
    return eq ? eq.logo : ''; 
}

export function getColor(nombre) { 
    const eq = getEquipo(nombre); 
    return eq ? eq.color : '#cccccc'; 
}

export function getColorTexto(nombre) { 
    const eq = getEquipo(nombre); 
    return eq ? eq.colorTexto : '#ffffff'; 
}

export function calcularPCT(jg, jp) {
    if ((jg + jp) === 0) return ".000";
    return "." + Math.round((jg / (jg + jp)) * 1000).toString().padStart(3, '0');
}

export function calcularDIF(jg, jp, liderJG, liderJP) {
    const diff = ((liderJG - jg) + (jp - liderJP)) / 2;
    return diff > 0 ? diff.toFixed(1) : "-";
}
