from abc import ABC, abstractmethod


class Usuario(ABC):
    """Cuenta del sistema (RF-09). No se instancia directo: se usa una subclase."""

    rol = ""  # cada subclase define el suyo; es el valor de la columna rol

    def __init__(self, nombre, correo, password_hash, id=None):
        nombre = str(nombre).strip()
        if not nombre:
            raise ValueError("El nombre no puede estar vacío.")
        correo = self.normalizar_correo(correo)
        usuario, arroba, dominio = correo.partition("@")
        if not (usuario and arroba and "." in dominio) or " " in correo or "@" in dominio:
            raise ValueError("El correo no es válido.")
        self.id = id
        self.nombre = nombre
        self.correo = correo
        self.password_hash = password_hash

    @staticmethod
    def normalizar_correo(correo):
        """Así «Ana@Mail.cl » y «ana@mail.cl» son la misma cuenta."""
        return str(correo).strip().lower()

    @abstractmethod
    def puede_gestionar_destinos(self) -> bool: ...

    @abstractmethod
    def puede_reservar(self) -> bool: ...


class Cliente(Usuario):
    rol = "cliente"

    def puede_gestionar_destinos(self):
        return False

    def puede_reservar(self):
        return True


class EjecutivoVentas(Usuario):
    rol = "ejecutivo"

    def puede_gestionar_destinos(self):
        return False

    def puede_reservar(self):
        return True


class Administrador(Usuario):
    rol = "administrador"

    def puede_gestionar_destinos(self):
        return True

    def puede_reservar(self):
        return False
