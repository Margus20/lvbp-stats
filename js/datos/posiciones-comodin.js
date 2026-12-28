// ============================================
// POSICIONES - SERIE DEL COMODÍN 2026-2027
// Solo los dos equipos clasificados (5to y 6to)
// Tiburones (5to) vs Magallanes (6to)
// Al mejor de 3 juegos - Tiburones tiene ventaja de local
// ============================================
export const POSICIONES_COMODIN = [
    {
        "nombre": "Tiburones",
        "nombreCorto": "Tiburones",
        "jj": 56,
        "jg": 29,
        "jp": 27,
        "pct": ".518",
        "dif": "-",
        "jr": 0,
        "racha": "G1",
        "posicion": 5,
        "claseFila": "fila-tiburones"
    },
    {
        "nombre": "Magallanes",
        "nombreCorto": "Magallanes",
        "jj": 56,
        "jg": 26,
        "jp": 30,
        "pct": ".464",
        "dif": "3.0",
        "jr": 0,
        "racha": "P4",
        "posicion": 6,
        "claseFila": "fila-magallanes"
    }
];

// Información del formato del comodín
export const INFO_COMODIN = {
    "titulo": "Serie del Comodín",
    "descripcion": "Al mejor de 3 juegos",
    "regla": "El 5to lugar (Tiburones) necesita 1 victoria para avanzar. El 6to lugar (Magallanes) necesita 2 victorias consecutivas para avanzar.",
    "estadio": "Estadio Universitario",
    "localFijo": "Tiburones",
    "visitanteFijo": "Magallanes"
};
