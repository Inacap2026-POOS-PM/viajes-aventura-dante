from datetime import date


class Paquete:
    """Paquete turístico que agrupa destinos (RF-05 a RF-08).

    Es una agregación: el paquete guarda referencias a destinos que
    existen por su cuenta; si se borra el paquete, los destinos siguen.
    """

    MIN_DESTINOS = 2  # RF-05: un paquete combina dos o más destinos

    def __init__(self, nombre, fecha_inicio, fecha_termino, cupos, destinos=None, id=None):
        self.id = id
        nombre = str(nombre).strip()
        if not nombre:
            raise ValueError("El nombre del paquete no puede estar vacío.")
        self.nombre = nombre
        self.fecha_inicio = self._a_fecha(fecha_inicio)
        self.fecha_termino = self._a_fecha(fecha_termino)
        if self.fecha_termino < self.fecha_inicio:
            raise ValueError("La fecha de término no puede ser anterior a la de inicio.")
        try:
            self.cupos = int(cupos)
        except (TypeError, ValueError):
            raise ValueError("Los cupos deben ser un número entero.") from None
        self.destinos = list(destinos or [])

    @staticmethod
    def _a_fecha(valor):
        if isinstance(valor, date):
            return valor
        try:
            return date.fromisoformat(str(valor).strip())
        except ValueError:
            raise ValueError("Fecha inválida, use el formato AAAA-MM-DD.") from None

    def validar_para_crear(self):
        """Reglas que se exigen al crear un paquete nuevo."""
        if len(self.destinos) < self.MIN_DESTINOS:
            raise ValueError("El paquete debe tener al menos dos destinos.")
        if self.cupos < 1:
            raise ValueError("Los cupos deben ser 1 o más.")

    def calcular_costo(self):
        """El costo es la suma de los precios de sus destinos (RF-08)."""
        return sum(destino.precio for destino in self.destinos)

    def esta_disponible(self, hoy=None):
        """Se puede vender si quedan cupos y el viaje aún no comienza (RF-07)."""
        hoy = hoy or date.today()
        return self.cupos > 0 and self.fecha_inicio >= hoy

    def __str__(self):
        costo = f"${self.calcular_costo():,}".replace(",", ".")
        estado = "disponible" if self.esta_disponible() else "NO disponible"
        nombres = ", ".join(d.nombre for d in self.destinos)
        return (f"[{self.id}] {self.nombre} | {self.fecha_inicio} a {self.fecha_termino} | "
                f"cupos: {self.cupos} | costo: {costo} | {estado}\n      Destinos: {nombres}")
