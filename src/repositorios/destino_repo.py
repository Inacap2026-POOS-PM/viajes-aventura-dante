import sqlite3

from src.conexion import conectar
from src.dominio.destino import Destino


class DestinoRepositorio:
    """Acceso a la tabla destino. Todas las consultas usan parámetros (?)."""

    @staticmethod
    def _a_objeto(fila):
        return Destino(fila["nombre"], fila["pais"], fila["descripcion"],
                       fila["precio"], id=fila["id"])

    def crear(self, destino):
        conexion = conectar()
        try:
            with conexion:
                cursor = conexion.execute(
                    "INSERT INTO destino (nombre, pais, descripcion, precio) VALUES (?, ?, ?, ?)",
                    (destino.nombre, destino.pais, destino.descripcion, destino.precio),
                )
                destino.id = cursor.lastrowid
        finally:
            conexion.close()
        return destino

    def listar(self, filtro=""):
        """Lista todos los destinos; si hay filtro, busca por nombre o país."""
        conexion = conectar()
        try:
            patron = f"%{filtro.strip()}%"  # el % es parte del valor, no del SQL
            filas = conexion.execute(
                "SELECT * FROM destino WHERE nombre LIKE ? OR pais LIKE ? ORDER BY nombre",
                (patron, patron),
            ).fetchall()
        finally:
            conexion.close()
        return [self._a_objeto(f) for f in filas]

    def buscar(self, id):
        conexion = conectar()
        try:
            fila = conexion.execute("SELECT * FROM destino WHERE id = ?", (id,)).fetchone()
        finally:
            conexion.close()
        return self._a_objeto(fila) if fila else None

    def actualizar(self, destino):
        conexion = conectar()
        try:
            with conexion:
                cursor = conexion.execute(
                    "UPDATE destino SET nombre = ?, pais = ?, descripcion = ?, precio = ? WHERE id = ?",
                    (destino.nombre, destino.pais, destino.descripcion, destino.precio, destino.id),
                )
        finally:
            conexion.close()
        return cursor.rowcount == 1

    def eliminar(self, id):
        """Borra un destino. Si está en un paquete, la llave foránea lo impide (RF-03)."""
        conexion = conectar()
        try:
            with conexion:
                cursor = conexion.execute("DELETE FROM destino WHERE id = ?", (id,))
        except sqlite3.IntegrityError:
            raise ValueError("No se puede eliminar: el destino está incluido en uno o más paquetes.") from None
        finally:
            conexion.close()
        return cursor.rowcount == 1
