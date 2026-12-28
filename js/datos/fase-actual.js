// ============================================
// CONFIGURACIÓN DE LA FASE ACTUAL DEL CAMPEONATO
// ============================================
// Este archivo controla qué fase del campeonato está activa.
// Para cambiar de fase en el futuro, solo modificaremos estos valores.

export const FASE_ACTUAL = {
    nombre: "Serie del Comodín",
    fase: "serie-comodin",
    inicio: "2026-12-29",
    fin: "2026-12-30",
    siguiente: "Round Robin",
    inicioSiguiente: "2027-01-02",
    equiposActivos: 2,
    totalJuegosPorEquipo: 3,
    mostrarColumnaJR: false,
    clasificadosDirectos: 0,
    equiposComodin: 2,
    esPlayoff: true,
    mostrarReglas: true,
    marcadorSerie: {
        tiburones: 0,
        magallanes: 0,
        juegosJugados: 0,
        ganador: null
    }
};
