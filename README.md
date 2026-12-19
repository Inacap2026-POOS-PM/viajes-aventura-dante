# Viajes Aventura

Sistema de gestión para la agencia de viajes **Viajes Aventura**, desarrollado en Python bajo el paradigma de Programación Orientada a Objetos (POO) con persistencia en SQLite. Se puede usar desde la consola (`main.py`) o desde una interfaz gráfica de escritorio (`interfaz.py`). Permite administrar destinos y paquetes turísticos, gestionar cuentas con autenticación segura (`bcrypt`) y control de acceso por roles, registrar reservas controlando cupos de forma atómica y auditar eventos de seguridad sin almacenar contraseñas.

Proyecto correspondiente a la Evaluación Sumativa 4 de **TI3021 — Programación Orientada a Objeto Seguro** (INACAP).

---

## Equipo y roles

Reparto de roles y responsabilidades según [`docs/03_backlog.md`](docs/03_backlog.md):

| Integrante | Usuario de GitHub | Rol | Responsabilidad principal |
| :--- | :--- | :--- | :--- |
| Dantes Burgos | [`@dante89777`](https://github.com/dante89777) | Responsable de Datos | Estructura base del proyecto, esquema SQLite, gestión de destinos y creación/configuración de paquetes (`HU-01` a `HU-05`, `HU-12`). |
| Damian Portiño | [`@DEIMIANCK`](https://github.com/DEIMIANCK) | Responsable de Seguridad | Registro de clientes, inicio de sesión seguro con `bcrypt` y flujo de reservas e historial (`HU-08` a `HU-11`). |
| Leandro Reyes | [`@LeandroReyesOnate`](https://github.com/LeandroReyesOnate) | Líder de proyecto y Responsable de Calidad | Costo y disponibilidad de paquetes, validación de entradas, control por roles, auditoría de seguridad, interfaz gráfica y documentación (`HU-06`, `HU-07`, `HU-13` a `HU-15`). |

---

## Estructura del proyecto

Árbol completo de carpetas y archivos del repositorio:

```text
viajes-aventura-dante/
├── README.md                                  Portada y documentación principal del repositorio
├── main.py                                    Punto de entrada, menú de consola y control de acceso por rol
├── interfaz.py                                Interfaz gráfica de escritorio (Tkinter) sobre las mismas capas de src/
├── requirements.txt                           Dependencias externas de Python (bcrypt y python-dotenv)
├── .env.example                               Plantilla de variables de entorno (sin credenciales reales)
├── .gitignore                                 Reglas de exclusión para Git (.env, agencia.db, __pycache__, etc.)
├── db/
│   └── 01_esquema.sql                         Esquema SQLite con todas las tablas del sistema y eventos_seguridad
├── src/
│   ├── __init__.py                            Inicialización del paquete src
│   ├── conexion.py                            Conexión a SQLite, activación de claves foráneas y creación de tablas
│   ├── validacion.py                          Validación segura de entradas en consola (enteros y texto)
│   ├── dominio/                               Entidades del negocio (POO)
│   │   ├── __init__.py                        Inicialización del paquete dominio
│   │   ├── destino.py                         Clase Destino y sus validaciones
│   │   ├── paquete.py                         Clase Paquete, cálculo de costo y control de fechas/cupos
│   │   ├── reserva.py                         Clase Reserva
│   │   └── usuario.py                         Clase base Usuario y subclases de rol (Administrador, Cliente, EjecutivoVentas)
│   ├── repositorios/                          Capa de acceso a datos con consultas parametrizadas (?)
│   │   ├── __init__.py                        Inicialización del paquete repositorios
│   │   ├── destino_repo.py                    CRUD y filtrado de destinos en SQLite
│   │   ├── paquete_repo.py                    Creación y listado de paquetes con sus destinos asociados
│   │   ├── reserva_repo.py                    Registro transaccional de reservas e historial por cliente
│   │   └── usuario_repo.py                    Persistencia y búsqueda de usuarios por correo
│   └── seguridad/                             Módulos de autenticación, cifrado y auditoría
│       ├── __init__.py                        Inicialización del paquete seguridad
│       ├── auditoria.py                       Registro parametrizado y consulta de eventos de seguridad (RF-16)
│       ├── claves.py                          Hashing y verificación de contraseñas con bcrypt
│       └── cuentas.py                         Registro de clientes, inicio de sesión y creación del admin inicial
├── docs/                                      Documentación técnica, planificación y diagramas
│   ├── 01_requerimientos.md                   Requerimientos funcionales y no funcionales
│   ├── 02_casos_de_uso.md                     Especificación de casos de uso y trazabilidad
│   ├── 03_backlog.md                          Product Backlog y asignación de historias de usuario
│   ├── 04_bpmn.md                             Descripción del flujo BPMN de reserva
│   ├── 05_clases.md                           Diagrama de clases del dominio y arquitectura
│   ├── 06_modelo_tablas.md                    Modelo entidad-relación y estructura de tablas SQLite
│   ├── 07_carta_gantt.md                      Planificación y cronograma del proyecto
│   ├── defensa_dante.md                       Apuntes de defensa técnica
│   └── img/                                   Imágenes de diagramas
│       ├── bpmn_reserva.png                   Diagrama BPMN del proceso de reserva
│       ├── interfaz_admin.png                 Captura de la interfaz gráfica (administrador)
│       ├── interfaz_cliente.png               Captura de la interfaz gráfica (cliente)
│       └── casos_de_uso.png                   Diagrama de casos de uso del sistema
└── TI3021_U4_Entrega1/                        Documentación de la primera entrega (formato INACAP)
    ├── README.md                              Resumen de la Entrega 1
    └── TI3021_U4_Entrega1_Requerimientos_INACAP.docx   Documento formal de requerimientos
```

> **Archivos locales (no versionados en Git):** `.env` (credenciales locales), `agencia.db` (base de datos SQLite generada en ejecución), `.vscode` (configuración local del editor) y las carpetas `__pycache__/` (caché de Python) se generan únicamente en el computador de cada integrante y están excluidos mediante `.gitignore`.

---

## Cómo ejecutarlo

**Requisitos previos:** Python 3.10 o superior y Git.

1. **Clonar el repositorio y entrar a la carpeta:**
   ```bash
   git clone https://github.com/Inacap2026-POOS-PM/viajes-aventura-dante.git
   cd viajes-aventura-dante
   ```

2. **Crear y activar el entorno virtual:**
   ```bash
   python -m venv .venv
   ```
   - **Windows (PowerShell):**
     ```powershell
     .venv\Scripts\Activate.ps1
     ```
   - **Windows (CMD):**
     ```cmd
     .venv\Scripts\activate.bat
     ```
   - **Linux / macOS:**
     ```bash
     source .venv/bin/activate
     ```

3. **Instalar las dependencias:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configurar las variables de entorno (`.env`):**
   Copia la plantilla `.env.example` a un archivo local `.env`:
   - **Windows:**
     ```powershell
     copy .env.example .env
     ```
   - **Linux / macOS:**
     ```bash
     cp .env.example .env
     ```
   Edita `.env` con tus propios valores locales (nunca subas este archivo al repositorio):

   | Variable | Descripción |
   | :--- | :--- |
   | `ADMIN_CORREO` | Correo electrónico para la cuenta inicial de administrador en tu entorno local. |
   | `ADMIN_CLAVE` | Contraseña propia para el administrador (mínimo 8 caracteres y distinta al valor de ejemplo `cambiar_esta_clave`). |

5. **Crear la base de datos SQLite desde `db/01_esquema.sql`:**
   ```bash
   python -c "from src.conexion import crear_tablas; crear_tablas()"
   ```
   *(Aplica `db/01_esquema.sql` para generar `agencia.db` con integridad referencial. Al iniciar `main.py`, el sistema también ejecuta `crear_tablas()` automáticamente si la base aún no existe.)*

6. **Ejecutar el programa** (elige una de las dos formas):
   - **Interfaz gráfica de escritorio:**
     ```bash
     python interfaz.py
     ```
   - **Menú de consola:**
     ```bash
     python main.py
     ```
   Las dos usan la misma base de datos y las mismas reglas de negocio y seguridad. Si no existe `.env`, el programa funciona igual, pero no crea la cuenta de administración; cualquier persona puede registrarse como cliente.

---

## Interfaz gráfica

`interfaz.py` es una aplicación de escritorio hecha con **Tkinter**, que viene incluido con Python, así que no necesita dependencias extra. No duplica la lógica: usa las mismas clases de `src/dominio`, los mismos repositorios y las mismas funciones de seguridad que el menú de consola.

| Pantalla | Qué permite |
| :--- | :--- |
| Inicio de sesión / Registro | Entrar con correo y contraseña (oculta) o crear una cuenta de cliente. Muestra el mismo mensaje si falla el correo o la clave. |
| Destinos | Ver y filtrar el catálogo. El administrador además crea, edita y elimina destinos. |
| Paquetes | Ver paquetes con fechas, cupos, costo calculado y disponibilidad. El administrador crea paquetes con 2 o más destinos; el cliente los reserva. |
| Mis reservas | El cliente ve solo su propio historial. |
| Eventos de seguridad | Solo el administrador: últimos 20 eventos, sin contraseñas. |

Cada botón protegido vuelve a verificar el rol antes de ejecutarse (`exigir_administrador`, `exigir_permiso_reserva`), así que ocultar la opción no es la única protección.

![Interfaz gráfica: vista del administrador](docs/img/interfaz_admin.png)

![Interfaz gráfica: reservas del cliente](docs/img/interfaz_cliente.png)

---

## Documentación

1. [Requerimientos funcionales y no funcionales](docs/01_requerimientos.md)
2. [Casos de uso](docs/02_casos_de_uso.md) — [Diagrama de casos de uso (PNG)](docs/img/casos_de_uso.png)
3. [Product Backlog y responsabilidades](docs/03_backlog.md)
4. [Diagrama BPMN del proceso de reserva](docs/04_bpmn.md) — [Diagrama BPMN (PNG)](docs/img/bpmn_reserva.png)
5. [Diagrama de clases (POO)](docs/05_clases.md)
6. [Modelo de tablas (SQLite)](docs/06_modelo_tablas.md)
7. [Carta Gantt](docs/07_carta_gantt.md)
8. [Apuntes de defensa](docs/defensa_dante.md)
9. [Entrega 1 — Requerimientos INACAP](TI3021_U4_Entrega1/README.md)

---

## Estado del proyecto

### Historias de usuario implementadas

| Historias | RF | Funcionalidad | Responsable | Issue | Estado |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Base | — | Estructura del proyecto, `db/01_esquema.sql` y conexión SQLite | Dantes Burgos | [#8](https://github.com/Inacap2026-POOS-PM/viajes-aventura-dante/issues/8) | Implementada |
| `HU-01` a `HU-03`, `HU-12` | `RF-01` a `RF-04` | CRUD de destinos con filtro y eliminación segura | Dantes Burgos | [#10](https://github.com/Inacap2026-POOS-PM/viajes-aventura-dante/issues/10) | Implementada |
| `HU-04` a `HU-07` | `RF-05` a `RF-08` | Paquetes con dos o más destinos, fechas, cupos, costo calculado y disponibilidad | Dantes Burgos / Leandro Reyes | [#12](https://github.com/Inacap2026-POOS-PM/viajes-aventura-dante/issues/12) | Implementada |
| `HU-08`, `HU-09` | `RF-09`, `RF-10` | Registro de clientes y autenticación segura con `bcrypt` | Damian Portiño | [#9](https://github.com/Inacap2026-POOS-PM/viajes-aventura-dante/issues/9) | Implementada |
| `HU-10`, `HU-11` | `RF-11` a `RF-13` | Reserva de paquetes con descuento atómico de cupos e historial por cliente | Damian Portiño | [#13](https://github.com/Inacap2026-POOS-PM/viajes-aventura-dante/issues/13) | Implementada |
| `HU-13`, `HU-14` | `RF-14`, `RF-15` | Validación de entradas en consola y control de acceso por rol en menú y lógica | Leandro Reyes | [#11](https://github.com/Inacap2026-POOS-PM/viajes-aventura-dante/issues/11) | Implementada |
| `HU-15` | `RF-16` | Registro y consulta de eventos de seguridad (últimos 20) sin almacenar contraseñas | Leandro Reyes | [#15](https://github.com/Inacap2026-POOS-PM/viajes-aventura-dante/issues/15) | Implementada |
| Extra | — | Interfaz gráfica de escritorio (`interfaz.py`) sobre las mismas capas del sistema | Leandro Reyes | — | Implementada |

### Pendiente / Fuera de alcance

- **No incluido en el menú actual:** cancelación de reservas desde consola y flujo de gestión para el rol `EjecutivoVentas` (la clase existe en `src/dominio/usuario.py`, pero el menú opera con `Administrador` y `Cliente`).
- **Fuera de alcance inicial:** pasarela de pagos, aplicación móvil y notificaciones externas (detallado en [`docs/01_requerimientos.md`](docs/01_requerimientos.md)).