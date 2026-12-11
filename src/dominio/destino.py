class Destino:
    """Un destino turístico del catálogo (RF-01 a RF-04)."""

    def __init__(self, nombre, pais, descripcion, precio, id=None):
        self.id = id
        self.nombre = nombre
        self.pais = pais
        self.descripcion = descripcion
        self.precio = precio

    # Las propiedades validan cada dato al asignarlo, así nunca existe
    # un Destino con datos inválidos (ni al crearlo ni al editarlo).
    @property
    def nombre(self):
        return self._nombre

    @nombre.setter
    def nombre(self, valor):
        valor = str(valor).strip()
        if not valor:
            raise ValueError("El nombre del destino no puede estar vacío.")
        self._nombre = valor

    @property
    def pais(self):
        return self._pais

    @pais.setter
    def pais(self, valor):
        valor = str(valor).strip()
        if not valor:
            raise ValueError("El país no puede estar vacío.")
        self._pais = valor

    @property
    def descripcion(self):
        return self._descripcion

    @descripcion.setter
    def descripcion(self, valor):
        self._descripcion = str(valor or "").strip()

    @property
    def precio(self):
        return self._precio

    @precio.setter
    def precio(self, valor):
        try:
            valor = int(valor)
        except (TypeError, ValueError):
            raise ValueError("El precio debe ser un número entero.") from None
        if valor < 0:
            raise ValueError("El precio no puede ser negativo.")
        self._precio = valor

    def __str__(self):
        return f"[{self.id}] {self.nombre} ({self.pais}) - ${self.precio:,}".replace(",", ".")
