from datetime import datetime


class Reserva:
    """Reserva de un paquete hecha por un cliente (RF-11 y RF-12)."""

    def __init__(self, cliente, paquete, fecha=None, estado="confirmada", id=None):
        if estado not in ("confirmada", "cancelada"):
            raise ValueError("El estado de la reserva no es válido.")
        self.id = id
        self.cliente = cliente
        self.paquete = paquete
        self.fecha = fecha or datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.estado = estado

    def __str__(self):
        return (f"[{self.id}] {self.paquete.nombre} | viaje: {self.paquete.fecha_inicio} "
                f"| reservado: {self.fecha} | {self.estado}")
