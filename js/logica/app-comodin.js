// ============================================
// ORQUESTADOR ESPECÍFICO PARA LA SERIE DEL COMODÍN
// ============================================

import { FASE_ACTUAL } from '../datos/fase-actual.js';
import { NOTICIAS } from '../datos/noticias.js';

import { 
    renderNoticias, 
    renderLideres, 
    renderPublicidad 
} from './render/index.js';

// 🆕 Renders propios del comodín (leen de los archivos -comodin)
import { renderPosicionesComodin } from './render/posiciones-comodin.js';
import { renderCalendarioComodin } from './render/calendario-comodin.js';
import { renderResultadosComodin } from './render/resultados-comodin.js';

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
// FUNCIÓN DE INICIALIZACIÓN PRINCIPAL
// ============================================
function inicializarComodin() {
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
    
    // 2. Renderizar todas las secciones
    try {
        renderPosicionesComodin();
        renderResultadosComodin();
        renderCalendarioComodin();
        renderNoticias();
        renderLideres();
        renderPublicidad();
    } catch (error) {
        console.error("Error al renderizar secciones:", error);
    }
    
    // 3. Botones de compartir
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
