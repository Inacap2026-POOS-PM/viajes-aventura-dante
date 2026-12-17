"""Viajes Aventura - programa principal (menú de consola)."""
from getpass import getpass

from src import conexion as db_conexion
from src.dominio.destino import Destino
from src.dominio.paquete import Paquete
from src.repositorios.destino_repo import DestinoRepositorio
from src.repositorios.paquete_repo import PaqueteRepositorio
from src.repositorios.reserva_repo import ReservaRepositorio
from src.repositorios.usuario_repo import UsuarioRepositorio
from src.seguridad.auditoria import listar_eventos, registrar_evento
from src.seguridad.cuentas import crear_admin_inicial, iniciar_sesion, registrar_cliente
from src.validacion import (
    leer_entero,
    leer_entero_opcional,
    leer_texto,
    leer_texto_opcional,
)

destinos = DestinoRepositorio()
paquetes = PaqueteRepositorio()
usuarios = UsuarioRepositorio()
reservas = ReservaRepositorio()


def pedir_id(mensaje):
    return leer_entero(mensaje, minimo=1)


def exigir_administrador(usuario):
    """Valida el rol dentro de la acción, no solo al ocultar el menú (RF-15)."""
    if usuario is None or usuario.rol != "administrador" or not usuario.puede_gestionar_destinos():
        raise PermissionError("Acceso denegado: solo un administrador puede realizar esta acción.")


def exigir_permiso_reserva(usuario):
    """Valida que el usuario tenga permiso para reservar o ver su historial (RF-15)."""
    if usuario is None or not usuario.puede_reservar():
        raise PermissionError("Acceso denegado: su rol no puede realizar reservas.")


def auditar_evento(tipo, detalle, usuario=None):
    """Abre conexión, registra un evento de seguridad y cierra la conexión (RF-16)."""
    conn = db_conexion.conectar()
    try:
        registrar_evento(conn, tipo, detalle, usuario=usuario)
    finally:
        conn.close()


# ---------------------------------------------------------------- destinos
def agregar_destino(usuario):
    exigir_administrador(usuario)
    destino = Destino(
        nombre=leer_texto("Nombre: "),
        pais=leer_texto("País: "),
        descripcion=leer_texto("Descripción: "),
        precio=leer_entero("Precio (solo números): ", minimo=1),
    )
    destinos.crear(destino)
    auditar_evento(
        "CREAR_DESTINO",
        f"Se creó el destino «{destino.nombre}» (id={destino.id}, país={destino.pais}).",
        usuario=usuario.correo,
    )
    print(f"Destino guardado con id {destino.id}.")


def listar_destinos():
    filtro = leer_texto_opcional("Filtrar por nombre o país (Enter para ver todos): ")
    lista = destinos.listar(filtro)
    if not lista:
        print("No hay destinos para mostrar.")
    for destino in lista:
        print(" ", destino)


def editar_destino(usuario):
    exigir_administrador(usuario)
    destino = destinos.buscar(pedir_id("Id del destino a editar: "))
    if destino is None:
        print("No existe un destino con ese id.")
        return
    print("Deje en blanco para mantener el valor actual.")
    nombre = leer_texto_opcional(f"Nombre [{destino.nombre}]: ", destino.nombre)
    pais = leer_texto_opcional(f"País [{destino.pais}]: ", destino.pais)
    descripcion = leer_texto_opcional(f"Descripción [{destino.descripcion}]: ", destino.descripcion)
    precio = leer_entero_opcional(f"Precio [{destino.precio}]: ", destino.precio, minimo=1)
    # Se arma un objeto nuevo: si un dato es inválido, el original no cambia.
    editado = Destino(nombre, pais, descripcion, precio, id=destino.id)
    destinos.actualizar(editado)
    print("Destino actualizado.")


def eliminar_destino(usuario):
    exigir_administrador(usuario)
    id_destino = pedir_id("Id del destino a eliminar: ")
    destino = destinos.buscar(id_destino)
    if destino is None:
        print("No existe un destino con ese id.")
        return
    confirmacion = leer_texto_opcional(f"¿Eliminar «{destino.nombre}»? (s/n): ", "n").lower()
    if confirmacion != "s":
        print("Operación cancelada.")
        return
    destinos.eliminar(id_destino)
    auditar_evento(
        "ELIMINAR_DESTINO",
        f"Se eliminó el destino «{destino.nombre}» (id={destino.id}).",
        usuario=usuario.correo,
    )
    print("Destino eliminado.")


# ---------------------------------------------------------------- paquetes
def crear_paquete(usuario):
    exigir_administrador(usuario)
    disponibles = destinos.listar()
    if not disponibles:
        print("Primero registre al menos un destino.")
        return
    for destino in disponibles:
        print(" ", destino)
    texto = leer_texto("Ids de los destinos separados por coma (ej: 1,3): ")
    por_id = {d.id: d for d in disponibles}
    elegidos = []
    for parte in texto.split(","):
        parte = parte.strip()
        if not parte:
            continue
        if not parte.isdigit() or int(parte) not in por_id:
            raise ValueError(f"El destino «{parte}» no existe.")
        if por_id[int(parte)] not in elegidos:
            elegidos.append(por_id[int(parte)])

    paquete = Paquete(
        nombre=leer_texto("Nombre del paquete: "),
        fecha_inicio=leer_texto("Fecha de inicio (AAAA-MM-DD): "),
        fecha_termino=leer_texto("Fecha de término (AAAA-MM-DD): "),
        cupos=leer_entero("Cupos: ", minimo=1),
        destinos=elegidos,
    )
    paquetes.crear(paquete)
    auditar_evento(
        "CREAR_PAQUETE",
        f"Se creó el paquete «{paquete.nombre}» (id={paquete.id}, cupos={paquete.cupos}).",
        usuario=usuario.correo,
    )
    print(f"Paquete guardado con id {paquete.id}. Costo calculado: "
          f"${paquete.calcular_costo():,}".replace(",", "."))


def listar_paquetes():
    lista = paquetes.listar()
    if not lista:
        print("No hay paquetes registrados.")
    for paquete in lista:
        print(" ", paquete)


# ---------------------------------------------------------------- auditoría
def ver_eventos_seguridad(usuario):
    exigir_administrador(usuario)
    conn = db_conexion.conectar()
    try:
        eventos = listar_eventos(conn, limite=20)
    finally:
        conn.close()
    if not eventos:
        print("No hay eventos de seguridad registrados.")
        return
    for evento in eventos:
        quien = evento["usuario"] or "sin usuario"
        print(
            f"  [{evento['id']}] {evento['fecha_hora']} | {evento['tipo']} | "
            f"usuario: {quien} | {evento['detalle']}"
        )


# ---------------------------------------------------------------- reservas
def reservar_paquete(cliente):
    exigir_permiso_reserva(cliente)
    lista = paquetes.listar()
    if not lista:
        print("No hay paquetes registrados.")
        return
    for paquete in lista:
        print(" ", paquete)
    paquete = paquetes.buscar(pedir_id("Id del paquete a reservar: "))
    if paquete is None:
        print("No existe un paquete con ese id.")
        return
    reserva = reservas.reservar(cliente, paquete)
    print(f"Reserva confirmada con el número {reserva.id}.")


def ver_historial(cliente):
    exigir_permiso_reserva(cliente)
    lista = reservas.historial(cliente)
    if not lista:
        print("Todavía no tiene reservas.")
    for reserva in lista:
        print(" ", reserva)


# ---------------------------------------------------------------- cuentas
def registrarse():
    nombre = leer_texto("Nombre: ")
    correo = leer_texto("Correo: ")
    clave = getpass("Contraseña (no se muestra al escribir): ")
    if getpass("Repita la contraseña: ") != clave:
        raise ValueError("Las contraseñas no coinciden.")
    registrar_cliente(usuarios, nombre, correo, clave)
    print("Cuenta creada. Ya puede iniciar sesión.")


def entrar():
    correo = leer_texto("Correo: ")
    clave = getpass("Contraseña (no se muestra al escribir): ")
    usuario = iniciar_sesion(usuarios, correo, clave)
    if usuario is None:
        # Mismo mensaje si falla el correo o la clave (RF-10).
        print("Correo o contraseña incorrectos.")
        return
    print(f"Bienvenido/a, {usuario.nombre}.")
    mostrar_menu(f"MENÚ {usuario.rol.upper()}", opciones_para(usuario), "Cerrar sesión")


# ---------------------------------------------------------------- menú
def opciones_para(usuario):
    """Arma el menú preguntándole al usuario qué puede hacer (RF-15)."""
    consultas = [
        ("Listar destinos", listar_destinos),
        ("Listar paquetes", listar_paquetes),
    ]
    lista = list(consultas)
    if usuario.rol == "administrador" and usuario.puede_gestionar_destinos():
        lista += [
            ("Agregar destino", lambda: agregar_destino(usuario)),
            ("Editar destino", lambda: editar_destino(usuario)),
            ("Eliminar destino", lambda: eliminar_destino(usuario)),
            ("Crear paquete", lambda: crear_paquete(usuario)),
            ("Ver eventos de seguridad", lambda: ver_eventos_seguridad(usuario)),
        ]
    if usuario.puede_reservar():
        # El usuario de la sesión queda fijo: no puede ver reservas de otro.
        lista += [
            ("Reservar paquete", lambda: reservar_paquete(usuario)),
            ("Mis reservas", lambda: ver_historial(usuario)),
        ]
    return {str(numero): opcion for numero, opcion in enumerate(lista, start=1)}


def mostrar_menu(titulo, opciones, texto_salida):
    while True:
        print(f"\n=== {titulo} ===")
        for clave, (texto, _) in opciones.items():
            print(f"{clave}. {texto}")
        print(f"0. {texto_salida}")
        opcion = str(leer_entero("Opción: ", minimo=0))
        if opcion == "0":
            return
        if opcion not in opciones:
            print("Opción no válida.")
            continue
        try:
            opciones[opcion][1]()
        except (ValueError, PermissionError) as error:
            # Errores de validación o permisos: se informan y el programa sigue.
            print(f"Error: {error}")


def main():
    db_conexion.crear_tablas()
    crear_admin_inicial(usuarios)
    inicio = {"1": ("Iniciar sesión", entrar), "2": ("Registrarse", registrarse)}
    mostrar_menu("VIAJES AVENTURA", inicio, "Salir")
    print("Hasta pronto.")


if __name__ == "__main__":
    main()
