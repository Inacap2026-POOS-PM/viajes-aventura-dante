# Viajes Aventura

Sistema de gestión para la agencia de viajes **Viajes Aventura**: destinos, paquetes turísticos, cuentas de usuario y reservas.
Proyecto de la Evaluación Sumativa 4 de **TI3021 — Programación Orientada a Objeto Seguro** (INACAP).

## Equipo y roles

| Integrante | Rol |
|---|---|
| (por definir) | Líder de Proyecto |
| Dantes Burgos | Responsable de Datos |
| Damian Portiño | Responsable de Seguridad |
| Leandro Reyes | Responsable de Calidad |

## Cómo ejecutarlo

Requisitos: Python 3.10 o superior.

```bash
git clone https://github.com/Inacap2026-POOS-PM/viajes-aventura-dante.git
cd viajes-aventura-dante
python -m venv .venv
.venv\Scripts\activate        # en Windows (en Linux/Mac: source .venv/bin/activate)
pip install -r requirements.txt
copy .env.example .env        # en Linux/Mac: cp .env.example .env  — luego completen los valores
python main.py
```

La base de datos `agencia.db` se crea sola la primera vez que se ejecuta el programa. No se sube al repositorio.

## Estructura

```text
main.py                  Menú principal
db/01_esquema.sql        Tablas de la base de datos (SQLite)
src/conexion.py          Conexión y creación de tablas
src/dominio/             Clases del negocio (Destino, Paquete, ...)
src/repositorios/        Acceso a datos, siempre con consultas parametrizadas (?)
src/seguridad/           Hash de contraseñas y control de acceso
docs/                    Requerimientos, diagramas, backlog y planificación
```

## Documentación

1. [Requerimientos](docs/01_requerimientos.md)
2. [Casos de uso](docs/02_casos_de_uso.md)
3. [Backlog](docs/03_backlog.md)
4. BPMN (pendiente: `docs/04_bpmn.md`)
5. [Diagrama de clases](docs/05_clases.md)
6. Modelo de tablas (pendiente: `docs/06_modelo_tablas.md`)
7. [Carta Gantt](docs/07_carta_gantt.md)
