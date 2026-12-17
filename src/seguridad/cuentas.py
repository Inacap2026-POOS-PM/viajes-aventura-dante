"""Registro, inicio de sesión y primera cuenta de administración."""
import os

from dotenv import load_dotenv

from src import conexion as db_conexion
from src.dominio.usuario import Administrador, Cliente, Usuario
from src.seguridad.auditoria import registrar_evento
from src.seguridad.claves import clave_correcta, crear_hash, validar_clave_nueva

CLAVE_DE_EJEMPLO = "cambiar_esta_clave"

# Si el correo no existe igual se compara contra este hash, para que la
# respuesta tarde lo mismo y no revele qué correos están registrados.
HASH_SENUELO = crear_hash("clave-que-nadie-usa")


def registrar_cliente(repo, nombre, correo, clave):
    """Quien se registra queda siempre como cliente: el rol no se pide."""
    validar_clave_nueva(clave)
    return repo.guardar(Cliente(nombre, correo, crear_hash(clave)))


def iniciar_sesion(repo, correo, clave):
    """Devuelve el usuario si los datos son correctos; si no, None."""
    usuario = repo.buscar(correo)
    hash_guardado = usuario.password_hash if usuario else HASH_SENUELO
    if clave_correcta(clave, hash_guardado) and usuario:
        return usuario

    # RF-16: registrar intento fallido sin guardar jamás la contraseña escrita.
    correo_normalizado = Usuario.normalizar_correo(correo) or None
    conn = db_conexion.conectar()
    try:
        registrar_evento(
            conn,
            "LOGIN_FALLIDO",
            "Intento de inicio de sesión con credenciales incorrectas.",
            usuario=correo_normalizado,
        )
    finally:
        conn.close()
    return None


def crear_admin_inicial(repo):
    """Crea el administrador definido en .env, si todavía no existe."""
    load_dotenv(db_conexion.RAIZ / ".env")
    correo = os.getenv("ADMIN_CORREO", "")
    clave = os.getenv("ADMIN_CLAVE", "")
    if not correo or not clave or clave == CLAVE_DE_EJEMPLO:
        print("Aviso: defina ADMIN_CORREO y una ADMIN_CLAVE propia en .env "
              "para crear la cuenta de administración.")
        return
    existente = repo.buscar(correo)
    if existente:
        if not existente.puede_gestionar_destinos():
            print("Aviso: ADMIN_CORREO ya pertenece a una cuenta que no es de administración.")
        return
    try:
        validar_clave_nueva(clave)
        repo.guardar(Administrador("Administrador", correo, crear_hash(clave)))
    except ValueError as error:
        print(f"Aviso: no se creó el administrador. {error}")
