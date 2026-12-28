// ============================================
// RENDER RESULTADOS - SERIE DEL COMODÍN 2026-2027
// Lee de resultados-comodin.js
// Pinta en #resultados-comodin-container
// Mismo formato que la temporada regular
// ============================================

import { RESULTADOS_COMODIN } from '../../datos/resultados-comodin.js';
import { getColor, getLogo, getColorTexto } from '../utils.js';

function formatearFechaLarga(fechaCorta) {
    if (!fechaCorta || typeof fechaCorta !== 'string') {
        return 'FECHA NO DISPONIBLE';
    }
    const mesesAbrev = {
        'ene': 0, 'feb': 1, 'mar': 2, 'abr': 3, 'may': 4, 'jun': 5,
        'jul': 6, 'ago': 7, 'sep': 8, 'oct': 9, 'nov': 10, 'dic': 11
    };
    const mesesCompletos = {
        'enero': 0, 'febrero': 1, 'marzo': 2, 'abril': 3, 'mayo': 4,
        'junio': 5, 'julio': 6, 'agosto': 7, 'septiembre': 8,
        'octubre': 9, 'noviembre': 10, 'diciembre': 11
    };
    let dia, mes, anio;
    if (fechaCorta.includes(' de ')) {
        const partes = fechaCorta.split(/\s+de\s+|\s+/).filter(p => p && p !== 'de');
        dia = parseInt(partes[0]);
        const nombreMes = partes[1] ? partes[1].toLowerCase() : '';
        anio = parseInt(partes[partes.length - 1]);
        mes = mesesCompletos[nombreMes];
    } else {
        const partes = fechaCorta.split(' ');
        dia = parseInt(partes[0]);
        const abrevMes = partes[1] ? partes[1].toLowerCase() : '';
        anio = parseInt(partes[2]);
        mes = mesesAbrev[abrevMes];
    }
    if (isNaN(dia) || mes === undefined || isNaN(anio)) {
        return fechaCorta.toUpperCase();
    }
    const fecha = new Date(anio, mes, dia);
    if (isNaN(fecha.getTime())) {
        return fechaCorta.toUpperCase();
    }
    const opciones = { weekday: 'long', day: '2-digit', month: 'long', year: 'numeric' };
    return fecha.toLocaleDateString('es-ES', opciones).toUpperCase();
}

export function renderResultadosComodin() {
    const container = document.getElementById("resultados-comodin-container");
    const section = document.getElementById("resultados-comodin");
    const titulo = section ? section.querySelector(".titulo-seccion") : null;
    if (!container) return;
    container.innerHTML = '';

    // Solo los juegos que ya tienen marcador (jugaron o están programados con score)
    const conMarcador = RESULTADOS_COMODIN.filter(j => (j.scoreLocal || '') !== '');

    if (conMarcador.length === 0) {
        if (titulo) {
            titulo.innerHTML = `<img src="https://raw.githubusercontent.com/Margus20/lvbp-stats/main/img/lvbp.png" class="logo-seccion"> Resultados del Comodín`;
        }
        container.innerHTML = '<p style="color:#aaa;text-align:center;">Aún no hay resultados del comodín.</p>';
        return;
    }

    // Título con la fecha larga del último juego con marcador
    const ultimo = conMarcador[conMarcador.length - 1];
    if (titulo) {
        titulo.innerHTML = `<img src="https://raw.githubusercontent.com/Margus20/lvbp-stats/main/img/lvbp.png" class="logo-seccion"> <span class="titulo-jornada-texto">RESULTADOS - ${formatearFechaLarga(ultimo.fecha)}</span>`;
    }

    conMarcador.forEach(r => {
        const card = document.createElement("div");
        card.className = "resultado-card" + (r.finalizado ? " finalizado" : "");

        // Bloque del marcador (siempre, porque ya filtramos los que tienen score)
        let infoMarcador = '<div class="marcador"><span class="carreras-visitante">' + r.scoreVisitante + '</span><span class="separador-marcador">-</span><span class="carreras-local">' + r.scoreLocal + '</span></div>';

        // Lado derecho: FINAL + innings si terminó, vacío si está programado
        if (r.finalizado) {
            let inningTxt = '<span class="innings-numero">' + (r.innings || '9') + '</span><span class="innings-label">Innings</span>';
            infoMarcador += '<div class="innings-info"><span class="finalizado-badge" style="background:#4caf50;color:#fff;padding:3px 8px;border-radius:4px;font-size:0.7rem;font-weight:bold;letter-spacing:1px;display:inline-block;margin-bottom:4px;">FINAL</span>' + inningTxt + '</div>';
        }

        // Línea de pitchers solo si hay alguno
        let pitchersHTML = '';
        if (r.pitcherGanador || r.pitcherPerdedor || r.pitcherSalvador) {
            pitchersHTML = '<div style="padding:8px 12px;font-size:0.75rem;color:#cccccc;background:#1a1a1a;border-top:1px solid #333;text-align:center;">';
            if (r.pitcherGanador) pitchersHTML += '<span style="color:#4ade80;font-weight:bold;">G: ' + r.pitcherGanador + '</span>';
            if (r.pitcherGanador && r.pitcherPerdedor) pitchersHTML += ' &nbsp;|&nbsp; ';
            if (r.pitcherPerdedor) pitchersHTML += '<span style="color:#f87171;font-weight:bold;">P: ' + r.pitcherPerdedor + '</span>';
            if (r.pitcherSalvador) pitchersHTML += ' &nbsp;|&nbsp; <span style="color:#60a5fa;font-weight:bold;">S: ' + r.pitcherSalvador + '</span>';
            pitchersHTML += '</div>';
        }

        card.innerHTML = `
            <div class="mitades">
                <div class="mitad" style="background-color: ${getColor(r.visitante)}"><img src="${getLogo(r.visitante)}" class="logo-resultado"><div class="nombre-equipo-res" style="color: ${getColorTexto(r.visitante)}">${r.visitante}</div></div>
                <div class="mitad" style="background-color: ${getColor(r.local)}"><img src="${getLogo(r.local)}" class="logo-resultado"><div class="nombre-equipo-res" style="color: ${getColorTexto(r.local)}">${r.local}</div></div>
                <div class="vs-central">VS</div>
            </div>
            <div class="info-marcador">${infoMarcador}</div>
            <div class="fecha-juego-res">${r.fecha}</div>
            ${pitchersHTML}`;
        container.appendChild(card);
    });
}
