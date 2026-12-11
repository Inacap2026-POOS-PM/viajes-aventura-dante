-- Esquema de la base de datos de Viajes Aventura (Paso 8)
-- Sale del modelo de tablas del Paso 6: 5 tablas.
-- Se puede ejecutar muchas veces gracias a IF NOT EXISTS.

CREATE TABLE IF NOT EXISTS usuario (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre        TEXT    NOT NULL,
    correo        TEXT    NOT NULL UNIQUE,
    password_hash TEXT    NOT NULL,
    rol           TEXT    NOT NULL DEFAULT 'cliente'
                  CHECK (rol IN ('administrador', 'ejecutivo', 'cliente'))
);

CREATE TABLE IF NOT EXISTS destino (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre      TEXT    NOT NULL,
    pais        TEXT    NOT NULL,
    descripcion TEXT    NOT NULL DEFAULT '',
    precio      INTEGER NOT NULL CHECK (precio >= 0)
);

CREATE TABLE IF NOT EXISTS paquete (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre        TEXT    NOT NULL,
    fecha_inicio  TEXT    NOT NULL,   -- formato AAAA-MM-DD
    fecha_termino TEXT    NOT NULL,
    cupos         INTEGER NOT NULL CHECK (cupos >= 0),
    CHECK (fecha_termino >= fecha_inicio)
);

-- Tabla intermedia N:M: un paquete tiene muchos destinos
-- y un destino puede estar en muchos paquetes.
CREATE TABLE IF NOT EXISTS paquete_destino (
    paquete_id INTEGER NOT NULL REFERENCES paquete(id) ON DELETE CASCADE,
    destino_id INTEGER NOT NULL REFERENCES destino(id) ON DELETE RESTRICT,
    PRIMARY KEY (paquete_id, destino_id)
);

CREATE TABLE IF NOT EXISTS reserva (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    usuario_id INTEGER NOT NULL REFERENCES usuario(id) ON DELETE RESTRICT,
    paquete_id INTEGER NOT NULL REFERENCES paquete(id) ON DELETE RESTRICT,
    fecha      TEXT    NOT NULL DEFAULT (datetime('now', 'localtime')),
    estado     TEXT    NOT NULL DEFAULT 'confirmada'
               CHECK (estado IN ('confirmada', 'cancelada'))
);
