// ============================================
// RENDER CALENDARIO - SERIE DEL CARIBE 2027
// Lee de calendario-serie-caribe.json (raíz)
// y pinta en #calendario-container-sc
// ============================================

// Banderas y colores por país (los logos oficiales van después)
const DATOS_SC = {
    'Venezuela':       { bandera: '🇻🇪', color: '#CF142B', texto: '#ffffff' },
    'México':          { bandera: '🇲🇽', color: '#006847', texto: '#ffffff' },
    'Rep. Dominicana': { bandera: '🇩🇴', color: '#002D62', texto: '#ffffff' },
    'Puerto Rico':     { bandera: '🇵🇷', color: '#ED1C24', texto: '#ffffff' },
    'Corea del Sur':   { bandera: '🇰🇷', color: '#003478', texto: '#ffffff' }
};

// Para los juegos de fase que aún no tienen rival definido
const FASE_INFO = {
    '3ro Lugar':     { bandera: '🥉', color: '#444', texto: '#fff' },
    '2do Lugar':     { bandera: '🥈', color: '#444', texto: '#fff' },
    '4to Lugar':     { bandera: '4º', color: '#444', texto: '#fff' },
    '1er Lugar':     { bandera: '🥇', color: '#444', texto: '#fff' },
    'Perdedor SF1':  { bandera: '❌', color: '#444', texto: '#fff' },
    'Perdedor SF2':  { bandera: '❌', color: '#444', texto: '#fff' },
    'Ganador SF1':   { bandera: '✅', color: '#444', texto: '#fff' },
    'Ganador SF2':   { bandera: '✅', color: '#444', texto: '#fff' }
};

function infoEquipo(nombre) {
    if (DATOS_SC[nombre]) return DATOS_SC[nombre];
    if (FASE_INFO[nombre]) return FASE_INFO[nombre];
    return { bandera: '⚾', color: '#555', texto: '#ffffff' };
}

// Convierte "1 Feb 2027" → "LUNES 01 DE FEBRERO DE 2027"
function formatearFechaLargaSC(fechaCorta) {
    if (!fechaCorta) return 'FECHA NO DISPONIBLE';
    const mesesAbrev = {
        'ene':0,'feb':1,'mar':2,'abr':3,'may':4,'jun':5,
        'jul':6,'ago':7,'sep':8,'oct':9,'nov':10,'dic':11
    };
    const partes = fechaCorta.split(' ');
    const dia = parseInt(partes[0]);
    const mes = mesesAbrev[partes[1] ? partes[1].toLowerCase() : ''];
    const anio = parseInt(partes[2]);
    if (isNaN(dia) || mes === undefined || isNaN(anio)) {
        return fechaCorta.toUpperCase();
    }
    const fecha = new Date(anio, mes, dia);
    if (isNaN(fecha.getTime())) return fechaCorta.toUpperCase();
    return fecha.toLocaleDateString('es-ES', {
        weekday: 'long', day: '2-digit', month: 'long', year: 'numeric'
    }).toUpperCase();
}

// Detecta si es el juego estelar del anfitrión (México local a las 10 PM)
function esEstelarAnfitrion(j) {
    return j.local === 'México' && (j.hora || '').includes('10:');
}

export async function renderCalendarioSerieCaribe() {
    const container = document.getElementById("calendario-container-sc");
    if (!container) return;
    container.innerHTML = '';

    let juegos = [];
    try {
        const resp = await fetch('calendario-serie-caribe.json');
        juegos = await resp.json();
    } catch (e) {
        console.error('No se pudo leer el calendario de la Serie del Caribe:', e);
        container.innerHTML = '<p style="color:#aaa;text-align:center;">Calendario no disponible por ahora.</p>';
        return;
    }

    if (!juegos.length) {
        container.innerHTML = '<p style="color:#aaa;text-align:center;">No hay juegos programados.</p>';
        return;
    }

    // Agrupar por fecha manteniendo el orden
    const fechas = [...new Set(juegos.map(j => j.fecha))];

    fechas.forEach(fecha => {
        const bloqueFecha = document.createElement('div');
        bloqueFecha.className = 'bloque-fecha-sc';
        bloqueFecha.style.cssText = 'margin-bottom: 28px;';

        const tituloFecha = document.createElement('h3');
        tituloFecha.style.cssText = `
            font-family: 'Bebas Neue', sans-serif;
            color: #f9a825;
            font-size: 1.5rem;
            letter-spacing: 1px;
            margin: 10px 0 14px 0;
            border-bottom: 2px solid rgba(249,168,37,0.4);
            padding-bottom: 6px;
        `;
        tituloFecha.textContent = formatearFechaLargaSC(fecha);
        bloqueFecha.appendChild(tituloFecha);

        const fila = document.createElement('div');
        fila.className = 'calendario-lista';
        fila.style.cssText = 'display: grid; grid-template-columns: repeat(auto-fill, minmax(280px, 1fr)); gap: 16px;';

        juegos.filter(j => j.fecha === fecha).forEach(j => {
            const card = document.createElement('div');
            const esEstelar = esEstelarAnfitrion(j);
            card.className = 'juego-card' + (esEstelar ? ' estelar-anfitrion' : '');
            if (esEstelar) {
                card.style.boxShadow = '0 0 0 2px #f9a825, 0 4px 14px rgba(249,168,37,0.35)';
            }

            const v = infoEquipo(j.visitante);
            const l = infoEquipo(j.local);

            const badgeEspecial = j.especial
                ? `<div style="background:#6a1b9a;color:#fff;font-size:0.7rem;font-weight:bold;padding:3px 8px;border-radius:4px;margin-bottom:5px;text-align:center;width:100%;">${j.especial}</div>`
                : '';
            const badgeEstelar = esEstelar
                ? `<div style="position:absolute;top:8px;right:8px;background:#f9a825;color:#1a1a2e;font-size:0.65rem;font-weight:800;padding:2px 7px;border-radius:4px;">⭐ ESTELAR</div>`
                : '';

            const infoInferior = `
                <div class="info-juego-cal">
                    <div class="hora-cal">🕐 ${j.hora}</div>
                    <div class="estadio-cal">${j.lugar || 'Estadio por confirmar'}</div>
                    <div class="transmision-cal">${j.transmision || 'Por confirmar'}</div>
                </div>`;

            card.style.position = 'relative';
            card.innerHTML = `
                ${badgeEstelar}
                <div class="mitades-cal">
                    ${badgeEspecial}
                    <div class="mitad-cal" style="background-color:${v.color}">
                        <div class="bandera-emoji" style="font-size:2.2rem;">${v.bandera}</div>
                        <div class="nombre-equipo-cal" style="color:${v.texto}">${j.visitante}</div>
                    </div>
                    <div class="mitad-cal" style="background-color:${l.color}">
                        <div class="bandera-emoji" style="font-size:2.2rem;">${l.bandera}</div>
                        <div class="nombre-equipo-cal" style="color:${l.texto}">${j.local}</div>
                    </div>
                    <div class="vs-central-cal">VS</div>
                </div>${infoInferior}`;
            fila.appendChild(card);
        });

        bloqueFecha.appendChild(fila);
        container.appendChild(bloqueFecha);
    });
}
