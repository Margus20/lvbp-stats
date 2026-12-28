// ============================================
// RENDER POSICIONES - SERIE DEL COMODÍN 2026-2027
// Solo los dos equipos clasificados (5to y 6to)
// Lee de posiciones-comodin.js
// ============================================

import { POSICIONES_COMODIN } from '../../datos/posiciones-comodin.js';
import { getEquipo } from '../utils.js';

export function renderPosicionesComodin() {
    const tbody = document.getElementById("comodin-body");
    if (!tbody) return;
    tbody.innerHTML = '';

    POSICIONES_COMODIN.forEach((pos, i) => {
        const equipo = getEquipo(pos.nombre);
        if (!equipo) return;
        const pct = pos.pct || '.000';
        // Usamos el DIF que ya viene precalculado en el archivo
        const dif = pos.dif || '-';
        // 🆕 La posición real viene del dato (5to y 6to), no del índice de la lista.
        // Si el dato no tuviera el campo, cae al índice como respaldo.
        const numeroPos = pos.posicion || (i + 1);

        const tr = document.createElement("tr");
        tr.className = equipo.claseFila || 'pos-comodin';

        // Ambos equipos están en zona comodín (color dorado)
        const posClase = 'pos-comodin';

        tr.innerHTML = `
            <td><span class="pos-badge ${posClase}">${numeroPos}</span></td>
            <td class="equipo-con-logo">
                <img src="${equipo.logo}" alt="${equipo.nombre}" class="logo-small">
                <span>${equipo.nombreCorto}</span>
            </td>
            <td>${pos.jj}</td>
            <td>${pos.jg}</td>
            <td>${pos.jp}</td>
            <td>${pct}</td>
            <td>${dif}</td>
            <td>${pos.racha}</td>
        `;
        tbody.appendChild(tr);
    });
}
