// ============================================
// ORQUESTADOR ESPECÍFICO PARA EL ROUND ROBIN
// Carga aislada: si una sección falla, las demás pintan
// Diagnóstico en consola (sin panel en pantalla)
// Con botón flotante de navegación
// ============================================

import { FASE_ACTUAL } from '../datos/fase-actual.js';
import { NOTICIAS } from '../datos/noticias.js';

import { 
    renderNoticias, 
    renderResultados, 
    renderLideres, 
    renderPublicidad 
} from './render/index.js';

// 🆕 Renders propios del round robin (leen de los datos nuevos)
import { renderPosicionesRoundRobin } from './render/posiciones-round-robin.js';
import { renderCalendarioRoundRobin } from './render/calendario-round-robin.js';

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
// CARGA AISLADA: si un módulo falla, los demás pintan
// El resultado queda solo en la consola del navegador
// ============================================
async function cargarSeccion(nombre, ruta, fn) {
    try {
        const mod = await import(ruta);
        if (typeof mod[fn] !== 'function') {
            throw new Error(`export "${fn}" no encontrado en ${ruta}`);
        }
        mod[fn]();
        console.log(`✅ ${nombre}`);
    } catch (e) {
        console.error(`❌ ${nombre}:`, e);
    }
}

// ============================================
// FUNCIÓN DE INICIALIZACIÓN PRINCIPAL
// ============================================
async function inicializarRoundRobin() {
    // Badge del header específico para esta página
    const badgeTitulo = document.getElementById('faseTitulo');
    if (badgeTitulo) {
        badgeTitulo.textContent = "ROUND ROBIN";
    }
    
    // 1. Menú hamburguesa
    const menuBtn = document.getElementById("menuBtn");
    if (menuBtn) {
        menuBtn.addEventListener("click", () => {
            document.getElementById("navMenu").classList.toggle("activo");
        });
    }
    
    // 2. Renderizar secciones propias del round robin (carga aislada)
    await cargarSeccion('Posiciones round robin', './render/posiciones-round-robin.js', 'renderPosicionesRoundRobin');
    await cargarSeccion('Calendario round robin', './render/calendario-round-robin.js', 'renderCalendarioRoundRobin');

    // 3. Renderizar secciones compartidas (siguen leyendo de la regular por ahora)
    try {
        renderNoticias();
        console.log('✅ Noticias');
    } catch (e) {
        console.error('❌ Noticias:', e);
    }

    try {
        renderResultados();
        console.log('✅ Resultados');
    } catch (e) {
        console.error('❌ Resultados:', e);
    }

    try {
        renderLideres();
        console.log('✅ Líderes');
    } catch (e) {
        console.error('❌ Líderes:', e);
    }

    try {
        renderPublicidad();
        console.log('✅ Publicidad');
    } catch (e) {
        console.error('❌ Publicidad:', e);
    }

    // 4. Botones de compartir
    try {
        renderizarBotonesCompartir();
    } catch (error) {
        console.error("Error en botones compartir:", error);
    }

    // 5. Crear el botón flotante de navegación
    try {
        if (!document.querySelector('.boton-flotante-nav')) {
            const contenedor = document.createElement('div');
            contenedor.className = 'boton-flotante-nav';
            
            const menu = document.createElement('div');
            menu.className = 'menu-flotante';
            menu.innerHTML = `
                <div class="menu-flotante-item" data-target="seccion-noticias"><i class="fas fa-newspaper"></i> <span>Noticias</span></div>
                <div class="menu-flotante-item" data-target="posiciones-rr"><i class="fas fa-trophy"></i> <span>Posiciones</span></div>
                <div class="menu-flotante-item" data-target="resultados"><i class="fas fa-baseball-ball"></i> <span>Resultados</span></div>
                <div class="menu-flotante-item" data-target="calendario"><i class="fas fa-calendar-alt"></i> <span>Calendario</span></div>
                <div class="menu-flotante-item" data-target="estadisticas-placeholder"><i class="fas fa-chart-bar"></i> <span>Estadísticas</span></div>
                <div class="menu-flotante-separador"></div>
                <div class="menu-flotante-item" data-target="inicio"><i class="fas fa-arrow-up"></i> <span>Ir al inicio</span></div>
            `;
            
            const boton = document.createElement('button');
            boton.className = 'btn-flotante-principal';
            boton.innerHTML = '<i class="fas fa-bars"></i>';
            boton.setAttribute('aria-label', 'Menú de navegación');
            boton.setAttribute('title', 'Navegación rápida');
            
            contenedor.appendChild(menu);
            contenedor.appendChild(boton);
            document.body.appendChild(contenedor);
            
            let menuAbierto = false;
            
            function toggleMenu() {
                menuAbierto = !menuAbierto;
                boton.innerHTML = menuAbierto ? '<i class="fas fa-times"></i>' : '<i class="fas fa-bars"></i>';
                menu.classList.toggle('visible', menuAbierto);
                boton.classList.toggle('activo', menuAbierto);
            }
            
            function navegarASeccion(targetId) {
                toggleMenu();
                if (targetId === 'inicio') {
                    window.scrollTo({ top: 0, behavior: 'smooth' });
                    return;
                }
                const seccion = document.getElementById(targetId);
                if (seccion) {
                    window.scrollTo({ top: seccion.getBoundingClientRect().top + window.pageYOffset - 20, behavior: 'smooth' });
                }
            }
            
            boton.addEventListener('click', (e) => { 
                e.stopPropagation(); 
                toggleMenu(); 
            });
            
            menu.querySelectorAll('.menu-flotante-item').forEach(item => {
                item.addEventListener('click', (e) => {
                    e.stopPropagation();
                    navegarASeccion(item.getAttribute('data-target'));
                });
            });
            
            document.addEventListener('click', (e) => {
                if (menuAbierto && !contenedor.contains(e.target)) {
                    toggleMenu();
                }
            });
        }
    } catch (error) {
        console.error("Error creando botón flotante:", error);
    }
}

// ============================================
// EJECUCIÓN GARANTIZADA
// ============================================
if (document.readyState === 'loading') {
    document.addEventListener("DOMContentLoaded", inicializarRoundRobin);
} else {
    inicializarRoundRobin();
}
