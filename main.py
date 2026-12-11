"""Viajes Aventura - programa principal (menú de consola)."""
from src.conexion import crear_tablas
from src.dominio.destino import Destino
from src.dominio.paquete import Paquete
from src.repositorios.destino_repo import DestinoRepositorio
from src.repositorios.paquete_repo import PaqueteRepositorio

destinos = DestinoRepositorio()
paquetes = PaqueteRepositorio()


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


# ---------------------------------------------------------------- menú
OPCIONES = {
    "1": ("Agregar destino", agregar_destino),
    "2": ("Listar destinos", listar_destinos),
    "3": ("Editar destino", editar_destino),
    "4": ("Eliminar destino", eliminar_destino),
    "5": ("Crear paquete", crear_paquete),
    "6": ("Listar paquetes", listar_paquetes),
}


def main():
    crear_tablas()
    while True:
        print("\n=== VIAJES AVENTURA ===")
        for clave, (texto, _) in OPCIONES.items():
            print(f"{clave}. {texto}")
        print("0. Salir")
        opcion = input("Opción: ").strip()
        if opcion == "0":
            print("Hasta pronto.")
            break
        if opcion not in OPCIONES:
            print("Opción no válida.")
            continue
        try:
            OPCIONES[opcion][1]()
        except ValueError as error:
            # Errores de validación: se informan y el programa sigue.
            print(f"Error: {error}")


if __name__ == "__main__":
    main()
