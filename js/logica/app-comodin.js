// ============================================
// ORQUESTADOR ESPECÍFICO PARA LA SERIE DEL COMODÍN
// Con imports dinámicos + panel de diagnóstico
// Si una sección falla, las demás siguen pintando
// ============================================

import { FASE_ACTUAL } from '../datos/fase-actual.js';
import { NOTICIAS } from '../datos/noticias.js';

import { 
    renderNoticias, 
    renderLideres, 
    renderPublicidad 
} from './render/index.js';

import { compartirEnRed, compartirSeccion, renderizarBotonesCompartir } from './compartir.js';

// ============================================
// EXPOSICIÓN GLOBAL PARA EL HTML
// ============================================
window.compartirEnRed = compartirEnRed;
window.compartirSeccion = compartirSeccion;

// ============================================
// MANEJO DE COMENTARIOS Y ARTÍCULOS
// ============================================
let comentarios = [];

window.abrirArticulo = function(id) {
    const noticia = NOTICIAS.find(n => n.id === id);
    if (!noticia) return;
    
    document.getElementById("articulo-contenido").innerHTML = `
        <div class="articulo-imagen-principal" style="margin-bottom: 25px; border-radius: 12px; overflow: hidden;">
            <img src="${noticia.imagen}" alt="${noticia.titulo}" style="width: 100%; height: auto; max-height: 400px; object-fit: cover; display: block;">
        </div>
        <h1 class="articulo-titulo">${noticia.titulo}</h1>
        <p class="articulo-fecha">${noticia.fecha} | LVBP al Día</p>
        <div class="articulo-texto">${noticia.contenido}</div>
    `;
    
    document.getElementById("articulo-completo").style.display = "block";
    document.getElementById("articulo-completo").scrollIntoView({ behavior: "smooth" });
};

window.cerrarArticulo = function() {
    document.getElementById("articulo-completo").style.display = "none";
    window.scrollTo({ top: 0, behavior: "smooth" });
};

// ============================================
// 🆕 PANEL DE DIAGNÓSTICO
// ============================================
const diagnostico = [];

function crearPanelDiagnostico() {
    const panel = document.createElement('div');
    panel.id = 'panel-diagnostico';
    panel.style.cssText = `
        position: fixed; bottom: 16px; left: 16px; z-index: 9999;
        background: #1a1a1a; color: #fff; border: 1px solid #444;
        border-radius: 10px; padding: 12px 16px; font-size: 0.75rem;
        font-family: monospace; max-width: 320px; box-shadow: 0 4px 20px rgba(0,0,0,0.5);
    `;
    panel.innerHTML = `<div style="font-weight:bold;margin-bottom:6px;color:#f9a825;">🔧 Diagnóstico Comodín</div><div id="diag-lista" style="line-height:1.6;"></div>`;
    document.body.appendChild(panel);
}

function pintarDiagnostico() {
    const lista = document.getElementById('diag-lista');
    if (!lista) return;
    lista.innerHTML = diagnostico.map(d => `<div>${d}</div>`).join('');
}

// 🆕 Helper: carga un módulo de forma aislada, si falla no tumba a los demás
async function cargarSeccion(nombre, ruta, fn) {
    try {
        const mod = await import(ruta);
        if (typeof mod[fn] !== 'function') {
            throw new Error(`export "${fn}" no encontrado en ${ruta}`);
        }
        mod[fn]();
        diagnostico.push(`✅ ${nombre}`);
    } catch (e) {
        console.error(`❌ ${nombre}:`, e);
        diagnostico.push(`❌ ${nombre}: ${e.message}`);
    }
    pintarDiagnostico();
}

// ============================================
// FUNCIÓN DE INICIALIZACIÓN PRINCIPAL
// ============================================
async function inicializarComodin() {
    crearPanelDiagnostico();

    // Badge del header específico para esta página
    const badgeTitulo = document.getElementById('faseTitulo');
    if (badgeTitulo) {
        badgeTitulo.textContent = "SERIE DEL COMODÍN";
    }
    
    // 1. Menú hamburguesa
    const menuBtn = document.getElementById("menuBtn");
    if (menuBtn) {
        menuBtn.addEventListener("click", () => {
            document.getElementById("navMenu").classList.toggle("activo");
        });
    }
    
    // 2. Renderizar secciones del comodín (carga aislada)
    await cargarSeccion('Posiciones comodín', './render/posiciones-comodin.js', 'renderPosicionesComodin');
    await cargarSeccion('Calendario comodín', './render/calendario-comodin.js', 'renderCalendarioComodin');
    await cargarSeccion('Resultados comodín', './render/resultados-comodin.js', 'renderResultadosComodin');

    // 3. Renderizar secciones compartidas (carga normal)
    try {
        renderNoticias();
        diagnostico.push('✅ Noticias');
    } catch (e) {
        console.error('❌ Noticias:', e);
        diagnostico.push('❌ Noticias: ' + e.message);
    }

    try {
        renderLideres();
        diagnostico.push('✅ Líderes');
    } catch (e) {
        console.error('❌ Líderes:', e);
        diagnostico.push('❌ Líderes: ' + e.message);
    }

    try {
        renderPublicidad();
        diagnostico.push('✅ Publicidad');
    } catch (e) {
        console.error('❌ Publicidad:', e);
        diagnostico.push('❌ Publicidad: ' + e.message);
    }

    pintarDiagnostico();

    // 4. Botones de compartir
    try {
        renderizarBotonesCompartir();
    } catch (error) {
        console.error("Error en botones compartir:", error);
    }
}

// ============================================
// EJECUCIÓN GARANTIZADA
// ============================================
if (document.readyState === 'loading') {
    document.addEventListener("DOMContentLoaded", inicializarComodin);
} else {
    inicializarComodin();
}
