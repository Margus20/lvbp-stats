// ============================================
// RENDER CALENDARIO - SERIE DEL COMODÍN 2026-2027
// Lee de calendario-comodin.js
// Pinta en #calendario-comodin-container
// Mismo formato que la temporada regular
// ============================================

import { CALENDARIO_COMODIN } from '../../datos/calendario-comodin.js';
import { CANALES } from '../../datos/canales.js';
import { getLogo, getColor, getColorTexto } from '../utils.js';

// ============================================
// 🆕 FUNCIÓN ROBUSTA: Acepta "29 Dic 2026" Y "29 de diciembre 2026"
// Nunca devuelve "INVALID DATE"
// ============================================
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
        'junio': 5, 'jul':': 6, 'agosto': 7, 'septiembre': 8,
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

// 🆕 Formatea un objeto Date real (para la fecha de hoy en días de descanso)
function formatearFechaDesdeDate(date) {
    const opciones = { weekday: 'long', day: '2-digit', month: 'long', year: 'numeric' };
    return date.toLocaleDateString('es-ES', opciones).toUpperCase();
}

// 🆕 Genera la tarjeta de descanso cuando no hay juegos ese día
function crearTarjetaDescanso(fechaTexto) {
    const card = document.createElement("div");
    card.className = "juego-card descanso-card";
    card.innerHTML = `
        <div class="mitades-cal" style="opacity: 0.7;">
            <div class="mitad-cal" style="background-color: #808080; display: flex; align-items: center; justify-content: center;">
                <img src="https://raw.githubusercontent.com/Margus20/lvbp-stats/main/img/lvbp.png" class="logo-calendario" style="width: 60px; height: 60px;">
            </div>
            <div class="mitad-cal" style="background-color: #808080; display: flex; align-items: center; justify-content: center;">
                <img src="https://raw.githubusercontent.com/Margus20/lvbp-stats/main/img/lvbp.png" class="logo-calendario" style="width: 60px; height: 60px;">
            </div>
            <div class="vs-central-cal" style="background: #666; color: #fff; font-size: 0.75rem; padding: 6px 10px; line-height: 1.1;">SIN<br>JUEGOS</div>
        </div>
        <div class="info-juego-cal" style="background: #2a2a2a;">
            <div style="color: #ffd700; font-weight: 700; font-size: 1rem; text-align: center; padding: 10px;">No hay juegos programados para esta fecha</div>
            <div style="color: #aaa; font-size: 0.8rem; text-align: center; padding-bottom: 8px;">Jornada de descanso</div>
        </div>`;
    return card;
}

export function renderCalendarioComodin() {
    const container = document.getElementById("calendario-comodin-container");
    const section = document.getElementById("calendario-comodin");
    const titulo = section ? section.querySelector(".titulo-seccion") : null;
    if (!container) return;
    container.innerHTML = '';

    // 🆕 FILTRO CLAVE: solo juegos pendientes (no finalizados).
    // Así, cuando el bot marque el martes 29 como finalizado,
    // el render pasa automáticamente al miércoles 30.
    const juegosPendientes = CALENDARIO_COMODIN.filter(j => !j.finalizado);

    // 🆕 CASO DE DÍA SIN JUEGOS: no hay pendientes
    if (juegosPendientes.length === 0) {
        const hoy = new Date();
        const fechaHoy = formatearFechaDesdeDate(hoy);
        if (titulo) {
            titulo.innerHTML = `<img src="https://raw.githubusercontent.com/Margus20/lvbp-stats/main/img/lvbp.png" class="logo-seccion"> <span class="titulo-jornada-texto">JORNADA - ${fechaHoy}</span>`;
        }
        container.appendChild(crearTarjetaDescanso(fechaHoy));
        return;
    }

    // 🆕 CASO NORMAL: mostrar SOLO el próximo juego pendiente.
    // Con un solo juego, el título sale automáticamente con la fecha larga.
    const proximoJuego = juegosPendientes[0];
    const juegosAMostrar = [proximoJuego];

    if (titulo && juegosAMostrar.length > 0) {
        const fechasUnicas = [...new Set(juegosAMostrar.map(j => j.fecha))];
        let textoFecha;
        if (fechasUnicas.length === 1) {
            textoFecha = formatearFechaLarga(fechasUnicas[0]);
        } else {
            textoFecha = "PRÓXIMOS JUEGOS";
        }
        titulo.innerHTML = `<img src="https://raw.githubusercontent.com/Margus20/lvbp-stats/main/img/lvbp.png" class="logo-seccion"> <span class="titulo-jornada-texto">JORNADA - ${textoFecha}</span>`;
    }

    juegosAMostrar.forEach(j => {
        const card = document.createElement("div");
        card.className = "juego-card" + (j.enVivo ? " en-vivo" : "") + (j.finalizado ? " finalizado" : "");

        const badgeDoble = j.dobleJornada ? `<div style="background: #d32f2f; color: #fff; font-size: 0.7rem; font-weight: bold; padding: 3px 8px; border-radius: 4px; margin-bottom: 5px; display: inline-block; text-align: center; width: 100%;">DOBLE JORNADA - JUEGO ${j.numeroJuego || '1'}</div>` : '';

        let infoInferior = '';
        if (j.finalizado && j.scoreLocal !== "") {
            infoInferior = `<div class="info-juego-cal finalizado-info"><div class="marcador-vivo"><span class="carreras-visitante">${j.scoreVisitante}</span><span class="separador-marcador">-</span><span class="carreras-local">${j.scoreLocal}</span></div><div class="inning-info"><span class="finalizado-badge">FINAL</span><span class="inning-numero">${j.innings || 9} Innings</span></div></div>`;
        } else if (j.enVivo && j.scoreLocal !== "") {
            infoInferior = `<div class="info-juego-cal en-vivo-info"><div class="marcador-vivo"><span class="carreras-visitante">${j.scoreVisitante}</span><span class="separador-marcador">-</span><span class="carreras-local">${j.scoreLocal}</span></div><div class="inning-info"><span class="en-vivo-badge"> EN VIVO</span><span class="inning-numero">Inning ${j.inning}</span></div></div>`;
        } else {
            const canalesHTML = (j.transmision || '').split('/').map(c => {
                const canal = CANALES.find(cn => cn.nombre.toLowerCase() === c.trim().toLowerCase());
                return canal ? `<img src="${canal.logo}" alt="${c.trim()}" class="logo-canal-cal" title="${c.trim()}">` : `<span class="canal-texto">${c.trim()}</span>`;
            }).join(' <span class="separador-canal">+</span> ');
            infoInferior = `<div class="info-juego-cal"><div class="hora-cal">🕐 ${j.hora}</div><div class="estadio-cal">${j.lugar || 'Estadio por confirmar'}</div><div class="transmision-cal">${canalesHTML}</div></div>`;
        }

        card.innerHTML = `
            <div class="mitades-cal">
                ${badgeDoble}
                <div class="mitad-cal" style="background-color: ${getColor(j.visitante)}"><img src="${getLogo(j.visitante)}" class="logo-calendario"><div class="nombre-equipo-cal" style="color: ${getColorTexto(j.visitante)}">${j.visitante}</div></div>
                <div class="mitad-cal" style="background-color: ${getColor(j.local)}"><img src="${getLogo(j.local)}" class="logo-calendario"><div class="nombre-equipo-cal" style="color: ${getColorTexto(j.local)}">${j.local}</div></div>
                <div class="vs-central-cal">VS</div>
            </div>${infoInferior}`;
        container.appendChild(card);
    });
}
