# Defensa — Dantes Burgos (Pasos 8, 10 y 12)

## Mi aporte
- **Paso 8:** estructura del proyecto, `db/01_esquema.sql` (5 tablas), `src/conexion.py` y el menú de `main.py`.
- **Paso 10 (HU-01, 02, 03, 12):** clase `Destino` y `DestinoRepositorio` con crear, listar (con filtro), editar y eliminar.
- **Paso 12 (HU-04 a 07):** clase `Paquete` con `calcular_costo()` y `esta_disponible()`, y `PaqueteRepositorio` que guarda el paquete y sus destinos en la tabla intermedia.

## Preguntas de defensa

**¿Para qué sirve `PRAGMA foreign_keys = ON`?**
SQLite trae las llaves foráneas desactivadas por defecto y hay que activarlas en cada conexión. Con esto la base de datos rechaza, por ejemplo, una reserva con un paquete inexistente, o borrar un destino que está dentro de un paquete (así se cumple RF-03 sin código extra).

**Si armáramos la consulta con una f-string, ¿qué podría hacer alguien malintencionado?**
Podría escribir SQL en el nombre del destino (por ejemplo `x'); DROP TABLE destino;--`) y ese texto se ejecutaría como parte de la consulta: inyección SQL. Con `?` el valor viaja separado del SQL y se guarda como texto común. Lo probamos: ese nombre quedó guardado como un destino más y la tabla no se borró.

**¿Por qué los destinos van en una tabla intermedia y no como texto dentro del paquete?**
Porque es una relación muchos a muchos: un paquete tiene varios destinos y un destino puede estar en varios paquetes. Con `paquete_destino` cada destino se guarda una sola vez, el costo se calcula siempre con el precio actual, las llaves foráneas impiden apuntar a destinos que no existen y se puede consultar fácilmente en qué paquetes está un destino.

## Decisiones técnicas
- Las validaciones están en las clases de dominio (propiedades de `Destino`, constructor de `Paquete`): un objeto con datos inválidos no se puede crear. El menú captura el `ValueError`, muestra el mensaje y el programa sigue funcionando.
- Crear un paquete hace dos inserciones dentro de un solo `with conexion:`: si falla una, se deshacen ambas.
- El precio se guarda como entero (pesos chilenos, sin decimales).

## Uso de IA
Usé IA para un primer borrador del código. Lo revisé y lo ajusté al modelo de tablas y a los issues del curso, probé cada criterio de "Listo cuando" (incluido un intento de inyección SQL) y verifiqué que las consultas usaran `?`.
