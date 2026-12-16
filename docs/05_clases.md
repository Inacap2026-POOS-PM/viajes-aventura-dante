# Diagrama de clases — Viajes Aventura

## Diagrama

```mermaid
classDiagram
    direction TB
    class Usuario {
        <<abstract>>
        -int id
        -str nombre
        -str correo
        -str password_hash
        +puede_gestionar_destinos()* bool
        +puede_reservar()* bool
    }
    class Cliente {
        +puede_gestionar_destinos() bool
        +puede_reservar() bool
    }
    class EjecutivoVentas {
        +puede_gestionar_destinos() bool
        +puede_reservar() bool
    }
    class Administrador {
        +puede_gestionar_destinos() bool
        +puede_reservar() bool
    }
    class Destino {
        -int id
        -str nombre
        -str pais
        -str descripcion
        -int precio
    }
    class Paquete {
        -int id
        -str nombre
        -date fecha_inicio
        -date fecha_termino
        -int cupos
        -list~Destino~ destinos
        +calcular_costo() int
        +esta_disponible() bool
    }
    class Reserva {
        -int id
        -datetime fecha
        -str estado
        +cancelar()
    }
    Usuario <|-- Cliente
    Usuario <|-- EjecutivoVentas
    Usuario <|-- Administrador
    Paquete "0..*" o-- "2..*" Destino : agrupa
    Cliente "1" --> "0..*" Reserva : realiza
    Reserva "0..*" --> "1" Paquete : corresponde a
```

## Explicación

| Concepto | Dónde se ve |
|---|---|
| **Clase abstracta** | `Usuario` no se instancia directamente: siempre se crea un `Cliente`, un `EjecutivoVentas` o un `Administrador`. |
| **Herencia** | Las tres clases de usuario heredan `id`, `nombre`, `correo` y `password_hash` de `Usuario`. |
| **Polimorfismo** | Cada subclase responde distinto a `puede_gestionar_destinos()` y `puede_reservar()`. El menú pregunta al objeto en vez de revisar el rol con `if`. |
| **Agregación** | Un `Paquete` agrupa **dos o más** `Destino` (RF-05). Si se borra el paquete, los destinos siguen existiendo; por eso es agregación (rombo vacío) y no composición. |
| **Asociación** | Un `Cliente` realiza **0 o más** `Reserva`, y cada `Reserva` corresponde a **un** `Paquete`. |
| **Encapsulamiento** | Los atributos son privados (`-`). En el código se validan con propiedades: no se puede crear un `Destino` con nombre vacío o precio negativo. |

## Métodos principales

- `Paquete.calcular_costo()`: suma el `precio` de sus destinos (RF-08). Nadie escribe el costo a mano.
- `Paquete.esta_disponible()`: verdadero si quedan cupos y el viaje aún no comienza (RF-07).
- `Reserva.cancelar()`: cambia el estado de la reserva a «cancelada».

## Relación con las tablas

Cada clase se guarda en una tabla del Paso 6: `Usuario` → `usuario` (con la columna `rol` que indica la subclase), `Destino` → `destino`, `Paquete` → `paquete`, la agregación `Paquete`–`Destino` → `paquete_destino` y `Reserva` → `reserva`.
