"""Viajes Aventura - programa principal (menú de consola)."""
from getpass import getpass

from src.conexion import crear_tablas
from src.dominio.destino import Destino
from src.dominio.paquete import Paquete
from src.repositorios.destino_repo import DestinoRepositorio
from src.repositorios.paquete_repo import PaqueteRepositorio
from src.repositorios.reserva_repo import ReservaRepositorio
from src.repositorios.usuario_repo import UsuarioRepositorio
from src.seguridad.cuentas import crear_admin_inicial, iniciar_sesion, registrar_cliente

destinos = DestinoRepositorio()
paquetes = PaqueteRepositorio()
usuarios = UsuarioRepositorio()
reservas = ReservaRepositorio()


def pedir_id(mensaje):
    texto = input(mensaje).strip()
    if not texto.isdigit():
        raise ValueError("El id debe ser un número entero.")
    return int(texto)


# ---------------------------------------------------------------- destinos
def agregar_destino():
    destino = Destino(
        nombre=input("Nombre: "),
        pais=input("País: "),
        descripcion=input("Descripción: "),
        precio=input("Precio (solo números): "),
    )
    destinos.crear(destino)
    print(f"Destino guardado con id {destino.id}.")


def listar_destinos():
    filtro = input("Filtrar por nombre o país (Enter para ver todos): ")
    lista = destinos.listar(filtro)
    if not lista:
        print("No hay destinos para mostrar.")
    for destino in lista:
        print(" ", destino)


def editar_destino():
    destino = destinos.buscar(pedir_id("Id del destino a editar: "))
    if destino is None:
        print("No existe un destino con ese id.")
        return
    print("Deje en blanco para mantener el valor actual.")
    nombre = input(f"Nombre [{destino.nombre}]: ") or destino.nombre
    pais = input(f"País [{destino.pais}]: ") or destino.pais
    descripcion = input(f"Descripción [{destino.descripcion}]: ") or destino.descripcion
    precio = input(f"Precio [{destino.precio}]: ") or destino.precio
    # Se arma un objeto nuevo: si un dato es inválido, el original no cambia.
    editado = Destino(nombre, pais, descripcion, precio, id=destino.id)
    destinos.actualizar(editado)
    print("Destino actualizado.")


def eliminar_destino():
    id = pedir_id("Id del destino a eliminar: ")
    destino = destinos.buscar(id)
    if destino is None:
        print("No existe un destino con ese id.")
        return
    if input(f"¿Eliminar «{destino.nombre}»? (s/n): ").strip().lower() != "s":
        print("Operación cancelada.")
        return
    destinos.eliminar(id)
    print("Destino eliminado.")


# ---------------------------------------------------------------- paquetes
def crear_paquete():
    disponibles = destinos.listar()
    if not disponibles:
        print("Primero registre al menos un destino.")
        return
    for destino in disponibles:
        print(" ", destino)
    texto = input("Ids de los destinos separados por coma (ej: 1,3): ")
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
        nombre=input("Nombre del paquete: "),
        fecha_inicio=input("Fecha de inicio (AAAA-MM-DD): "),
        fecha_termino=input("Fecha de término (AAAA-MM-DD): "),
        cupos=input("Cupos: "),
        destinos=elegidos,
    )
    paquetes.crear(paquete)
    print(f"Paquete guardado con id {paquete.id}. Costo calculado: "
          f"${paquete.calcular_costo():,}".replace(",", "."))


def listar_paquetes():
    lista = paquetes.listar()
    if not lista:
        print("No hay paquetes registrados.")
    for paquete in lista:
        print(" ", paquete)


# ---------------------------------------------------------------- reservas
def reservar_paquete(cliente):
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
    lista = reservas.historial(cliente)
    if not lista:
        print("Todavía no tiene reservas.")
    for reserva in lista:
        print(" ", reserva)


# ---------------------------------------------------------------- cuentas
def registrarse():
    nombre = input("Nombre: ")
    correo = input("Correo: ")
    clave = getpass("Contraseña (no se muestra al escribir): ")
    if getpass("Repita la contraseña: ") != clave:
        raise ValueError("Las contraseñas no coinciden.")
    registrar_cliente(usuarios, nombre, correo, clave)
    print("Cuenta creada. Ya puede iniciar sesión.")


def entrar():
    correo = input("Correo: ")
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
    """Arma el menú preguntándole al usuario qué puede hacer."""
    consultas = [
        ("Listar destinos", listar_destinos),
        ("Listar paquetes", listar_paquetes),
    ]
    gestion = [
        ("Agregar destino", agregar_destino),
        ("Editar destino", editar_destino),
        ("Eliminar destino", eliminar_destino),
        ("Crear paquete", crear_paquete),
    ]
    lista = list(consultas)
    if usuario.puede_gestionar_destinos():
        lista += gestion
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
        opcion = input("Opción: ").strip()
        if opcion == "0":
            return
        if opcion not in opciones:
            print("Opción no válida.")
            continue
        try:
            opciones[opcion][1]()
        except ValueError as error:
            # Errores de validación: se informan y el programa sigue.
            print(f"Error: {error}")


def main():
    crear_tablas()
    crear_admin_inicial(usuarios)
    inicio = {"1": ("Iniciar sesión", entrar), "2": ("Registrarse", registrarse)}
    mostrar_menu("VIAJES AVENTURA", inicio, "Salir")
    print("Hasta pronto.")


if __name__ == "__main__":
    main()
