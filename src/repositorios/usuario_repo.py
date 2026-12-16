import sqlite3

from src.conexion import conectar
from src.dominio.usuario import Administrador, Cliente, EjecutivoVentas, Usuario

CLASES_POR_ROL = {clase.rol: clase for clase in (Cliente, EjecutivoVentas, Administrador)}


class UsuarioRepositorio:
    """Acceso a la tabla usuario. Todas las consultas usan parámetros (?)."""

    def guardar(self, usuario):
        conexion = conectar()
        try:
            with conexion:
                cursor = conexion.execute(
                    "INSERT INTO usuario (nombre, correo, password_hash, rol) VALUES (?, ?, ?, ?)",
                    (usuario.nombre, usuario.correo, usuario.password_hash, usuario.rol),
                )
                usuario.id = cursor.lastrowid
        except sqlite3.IntegrityError:
            # El correo es UNIQUE en la base de datos.
            raise ValueError("No se pudo registrar: ese correo ya tiene una cuenta.") from None
        finally:
            conexion.close()
        return usuario

    def buscar(self, correo):
        """Devuelve el usuario con ese correo, o None si no existe."""
        conexion = conectar()
        try:
            fila = conexion.execute(
                "SELECT * FROM usuario WHERE correo = ?",
                (Usuario.normalizar_correo(correo),),
            ).fetchone()
        finally:
            conexion.close()
        if fila is None:
            return None
        clase = CLASES_POR_ROL[fila["rol"]]
        return clase(fila["nombre"], fila["correo"], fila["password_hash"], id=fila["id"])
