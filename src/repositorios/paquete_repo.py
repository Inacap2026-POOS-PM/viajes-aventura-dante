from src.conexion import conectar
from src.dominio.destino import Destino
from src.dominio.paquete import Paquete


class PaqueteRepositorio:
    """Acceso a las tablas paquete y paquete_destino."""

    def crear(self, paquete):
        paquete.validar_para_crear()
        conexion = conectar()
        try:
            # Un solo "with": si falla cualquier INSERT se deshace todo
            # y no queda un paquete a medias sin sus destinos.
            with conexion:
                cursor = conexion.execute(
                    "INSERT INTO paquete (nombre, fecha_inicio, fecha_termino, cupos) VALUES (?, ?, ?, ?)",
                    (paquete.nombre, paquete.fecha_inicio.isoformat(),
                     paquete.fecha_termino.isoformat(), paquete.cupos),
                )
                paquete.id = cursor.lastrowid
                for destino in paquete.destinos:
                    conexion.execute(
                        "INSERT INTO paquete_destino (paquete_id, destino_id) VALUES (?, ?)",
                        (paquete.id, destino.id),
                    )
        finally:
            conexion.close()
        return paquete

    def _destinos_de(self, conexion, paquete_id):
        filas = conexion.execute(
            """SELECT d.* FROM destino d
               JOIN paquete_destino pd ON pd.destino_id = d.id
               WHERE pd.paquete_id = ? ORDER BY d.nombre""",
            (paquete_id,),
        ).fetchall()
        return [Destino(f["nombre"], f["pais"], f["descripcion"], f["precio"], id=f["id"]) for f in filas]

    def _a_objeto(self, conexion, fila):
        return Paquete(fila["nombre"], fila["fecha_inicio"], fila["fecha_termino"], fila["cupos"],
                       destinos=self._destinos_de(conexion, fila["id"]), id=fila["id"])

    def listar(self):
        conexion = conectar()
        try:
            filas = conexion.execute("SELECT * FROM paquete ORDER BY fecha_inicio").fetchall()
            return [self._a_objeto(conexion, f) for f in filas]
        finally:
            conexion.close()

    def buscar(self, id):
        conexion = conectar()
        try:
            fila = conexion.execute("SELECT * FROM paquete WHERE id = ?", (id,)).fetchone()
            return self._a_objeto(conexion, fila) if fila else None
        finally:
            conexion.close()
