# Modelo de tablas — Viajes Aventura

Muestra cómo se guardan los datos en la base de datos (SQLite).

## Diagrama

```mermaid
erDiagram
    usuario {
        INTEGER id PK
        TEXT nombre
        TEXT correo UK
        TEXT password_hash
        TEXT rol
    }
    destino {
        INTEGER id PK
        TEXT nombre
        TEXT pais
        TEXT descripcion
        INTEGER precio
    }
    paquete {
        INTEGER id PK
        TEXT nombre
        TEXT fecha_inicio
        TEXT fecha_termino
        INTEGER cupos
    }
    paquete_destino {
        INTEGER paquete_id PK, FK
        INTEGER destino_id PK, FK
    }
    reserva {
        INTEGER id PK
        INTEGER usuario_id FK
        INTEGER paquete_id FK
        TEXT fecha
        TEXT estado
    }

    usuario ||--o{ reserva : realiza
    paquete ||--o{ reserva : recibe
    paquete ||--|{ paquete_destino : incluye
    destino ||--o{ paquete_destino : "forma parte de"
```
