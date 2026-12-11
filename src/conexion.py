import sqlite3
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent


def conectar():
    conexion = sqlite3.connect(RAIZ / "agencia.db")
    conexion.row_factory = sqlite3.Row
    # SQLite trae las llaves foráneas apagadas por defecto: hay que activarlas
    # en cada conexión para que se respeten las relaciones.
    conexion.execute("PRAGMA foreign_keys = ON")
    return conexion


def crear_tablas():
    sql = (RAIZ / "db" / "01_esquema.sql").read_text(encoding="utf-8")
    conexion = conectar()
    try:
        conexion.executescript(sql)
    finally:
        conexion.close()
