import sqlite3
from datetime import date

from src.conexion import conectar
from src.dominio.reserva import Reserva
from src.repositorios.paquete_repo import PaqueteRepositorio


class ReservaRepositorio:
    """Acceso a la tabla reserva. Todas las consultas usan parámetros (?)."""

    def reservar(self, cliente, paquete):
        """Descuenta un cupo y guarda la reserva: se hacen las dos o ninguna."""
        if paquete.fecha_inicio < date.today():
            raise ValueError("No se puede reservar: el viaje ya comenzó.")
        reserva = Reserva(cliente, paquete)
        conexion = conectar()
        try:
            with conexion:
                cursor = conexion.execute(
                    "UPDATE paquete SET cupos = cupos - 1 WHERE id = ? AND cupos > 0",
                    (paquete.id,),
                )
                if cursor.rowcount == 0:
                    raise ValueError("No quedan cupos para este paquete.")
                cursor = conexion.execute(
                    "INSERT INTO reserva (usuario_id, paquete_id, fecha, estado) VALUES (?, ?, ?, ?)",
                    (cliente.id, paquete.id, reserva.fecha, reserva.estado),
                )
                reserva.id = cursor.lastrowid
        except sqlite3.IntegrityError:
            # El "with" ya deshizo el descuento del cupo.
            raise ValueError("No se pudo guardar la reserva.") from None
        finally:
            conexion.close()
        return reserva

    def historial(self, cliente):
        """Devuelve solo las reservas del cliente recibido (RF-13)."""
        conexion = conectar()
        try:
            filas = conexion.execute(
                "SELECT * FROM reserva WHERE usuario_id = ? ORDER BY fecha, id",
                (cliente.id,),
            ).fetchall()
        finally:
            conexion.close()
        paquetes = PaqueteRepositorio()
        return [Reserva(cliente, paquetes.buscar(f["paquete_id"]), f["fecha"], f["estado"], id=f["id"])
                for f in filas]
