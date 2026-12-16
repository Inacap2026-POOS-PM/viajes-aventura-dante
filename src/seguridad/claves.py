"""Hash y verificación de contraseñas con bcrypt (RNF-01)."""
import bcrypt

# bcrypt solo trabaja con los primeros 72 bytes de una clave.
LARGO_MINIMO = 8
MAXIMO_BYTES = 72


def validar_clave_nueva(clave: str) -> None:
    """Reglas que se exigen al crear una cuenta."""
    if len(clave) < LARGO_MINIMO or not clave.strip():
        raise ValueError(f"La contraseña debe tener al menos {LARGO_MINIMO} caracteres.")
    if len(clave.encode()) > MAXIMO_BYTES:
        raise ValueError("La contraseña es demasiado larga.")


def crear_hash(clave: str) -> str:
    return bcrypt.hashpw(clave.encode(), bcrypt.gensalt()).decode()


def clave_correcta(clave: str, hash_guardado: str) -> bool:
    # Una clave más larga que el límite nunca pudo registrarse.
    if len(clave.encode()) > MAXIMO_BYTES:
        return False
    return bcrypt.checkpw(clave.encode(), hash_guardado.encode())
