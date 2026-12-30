// ============================================
// RENDER POSICIONES - ROUND ROBIN 2026-2027
// Lee de posiciones-round-robin.js
// Pinta en #round-robin-body
// ============================================

import { POSICIONES_RR, TOTAL_JUEGOS_RR } from '../../datos/posiciones-round-robin.js';
import { getEquipo } from '../utils.js';

export function renderPosicionesRoundRobin() {
    const tbody = document.getElementById("round-robin-body");
    if (!tbody) return;
    tbody.innerHTML = '';

    POSICIONES_RR.forEach((pos) => {
        const equipo = getEquipo(pos.nombre);
        if (!equipo) return;
        const pct = pos.pct || '.000';
        const dif = pos.dif || '-';
        // Juegos restantes = total de la fase (16) menos los jugados
        const jr = TOTAL_JUEGOS_RR - parseInt(pos.jj);

        const tr = document.createElement("tr");
        tr.className = equipo.claseFila;

        // El color del recuadro viene del dato (claseBadge)
        const posClase = pos.claseBadge || 'pos-clasificacion';
        // El número viene del dato (numero), no del índice
        const numeroPos = pos.numero;

        tr.innerHTML = `<td><span class="pos-badge ${posClase}">${numeroPos}</span></td><td class="equipo-con-logo"><img src="${equipo.logo}" alt="${equipo.nombre}" class="logo-small"><span>${equipo.nombreCorto}</span></td><td>${pos.jj}</td><td>${pos.jg}</td><td>${pos.jp}</td><td>${pct}</td><td>${dif}</td><td>${jr}</td><td>${pos.racha}</td>`;
        tbody.appendChild(tr);
    });
}
