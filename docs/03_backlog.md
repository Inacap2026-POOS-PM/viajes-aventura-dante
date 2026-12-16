# Product Backlog — Viajes Aventura

## 1. Objetivo

Este Product Backlog convierte los requerimientos funcionales en historias de usuario que pueden distribuirse y desarrollarse en dos sprints. Las historias están ordenadas dando prioridad a las funciones esenciales para disponer de una primera versión operativa.

**Roles utilizados:** Administrador, Ejecutivo de ventas y Cliente, definidos en `02_casos_de_uso.md`.

## 2. Historias de usuario

> **Responsables:** reparto confirmado por el equipo el 16/12. Se equilibró la carga moviendo HU-06 y HU-07 a Leandro Reyes, que como Responsable de Calidad también se encarga de probarlas. Quedan 6 historias para Dantes, 4 para Damian y 5 para Leandro.

| ID | RF | Historia de usuario | Criterios de aceptación | Responsable | Prioridad | Sprint |
|---|---|---|---|---|---|---|
| HU-01 | RF-01 | Como administrador quiero registrar destinos para mantener actualizado el catálogo turístico. | - Guarda un destino con los campos obligatorios válidos. - Rechaza el registro si faltan datos obligatorios. | Dantes Burgos | Alta | 1 |
| HU-02 | RF-02 | Como administrador quiero modificar destinos para mantener su información actualizada. | - Permite editar un destino existente. - Al consultar nuevamente se muestran los cambios guardados. | Dantes Burgos | Alta | 1 |
| HU-03 | RF-04 | Como cliente quiero consultar los destinos para conocer las alternativas turísticas disponibles. | - Muestra destinos registrados. - Permite filtrar por nombre o ubicación. | Dantes Burgos | Alta | 1 |
| HU-04 | RF-05 | Como administrador quiero crear paquetes con varios destinos para ofrecer viajes combinados. | - Permite seleccionar al menos dos destinos existentes. - El paquete queda guardado con los destinos seleccionados. | Dantes Burgos | Alta | 1 |
| HU-05 | RF-06 | Como administrador quiero configurar fechas, cupos y costo de un paquete para definir sus condiciones de venta. | - Acepta fechas coherentes, cupos mayores que cero y costo válido. - Rechaza fechas invertidas, cupos no positivos y costos negativos. | Dantes Burgos | Alta | 1 |
| HU-06 | RF-08 | Como ejecutivo de ventas quiero calcular el costo de un paquete para informar su precio al cliente. | - El total coincide con la suma de los costos aplicables de los destinos. - No calcula con valores faltantes o negativos. | Leandro Reyes | Alta | 1 |
| HU-07 | RF-07 | Como cliente quiero consultar la disponibilidad de un paquete para saber si puedo reservarlo. | - Informa disponibilidad según fechas y cupos. - Informa no disponible cuando no cumple las condiciones. | Leandro Reyes | Alta | 1 |
| HU-08 | RF-09 | Como cliente quiero registrar una cuenta para utilizar las funciones de reserva. | - Registra una cuenta con datos válidos. - Rechaza datos obligatorios vacíos y cuentas duplicadas. | Damian Portiño | Alta | 1 |
| HU-09 | RF-10 | Como cliente quiero iniciar sesión para acceder de forma autenticada al sistema. | - Permite el acceso con credenciales correctas. - Deniega el acceso con credenciales incorrectas. | Damian Portiño | Alta | 1 |
| HU-10 | RF-11, RF-12 | Como cliente quiero reservar un paquete disponible para dejar registrada mi solicitud de viaje. | - Permite reservar solo si el cliente inició sesión y el paquete está disponible. - Guarda cliente, paquete, fecha y estado. - La reserva continúa disponible después de reiniciar el sistema. | Damian Portiño | Alta | 1 |
| HU-11 | RF-13 | Como cliente quiero consultar mi historial para revisar mis reservas anteriores. | - Muestra las reservas asociadas al cliente autenticado. - No permite consultar el historial privado de otro cliente. | Damian Portiño | Media | 2 |
| HU-12 | RF-03 | Como administrador quiero eliminar destinos para retirar del catálogo aquellos que ya no se ofrecen. | - Solicita confirmación. - Impide eliminar destinos con asociaciones que generen inconsistencias. | Dantes Burgos | Media | 2 |
| HU-13 | RF-14 | Como usuario quiero que el sistema valide mis datos para evitar registros y operaciones incorrectas. | - Identifica los campos inválidos. - No guarda datos cuando una validación falla. | Leandro Reyes | Alta | 1 |
| HU-14 | RF-15 | Como usuario quiero que mis credenciales y datos sensibles estén protegidos para utilizar el sistema con seguridad. | - Las contraseñas no se guardan en texto plano. - Las funciones administrativas requieren el rol correspondiente. | Leandro Reyes | Alta | 1 |
| HU-15 | RF-16 | Como administrador quiero consultar eventos de seguridad para revisar intentos fallidos y cambios importantes. | - Registra intentos de inicio de sesión fallidos y cambios críticos. - Cada evento incluye tipo y fecha/hora, sin contraseñas. | Leandro Reyes | Media | 2 (al final) |

## 3. Planificación de sprints

| Sprint | Objetivo | Historias incluidas | Entregable esperado |
|---|---|---|---|
| Sprint 1 | Construir el flujo principal del sistema: catálogo, paquetes, cuentas, autenticación y reserva con persistencia y validaciones básicas. | HU-01 a HU-10, HU-13 y HU-14 | Primera versión funcional que permita administrar destinos y paquetes, registrar/iniciar sesión y realizar reservas almacenadas en la base de datos. |
| Sprint 2 | Completar funciones complementarias, reforzar controles y realizar pruebas de integración. | HU-11, HU-12 y HU-15 | Historial de reservas, eliminación controlada de destinos, auditoría básica y pruebas finales. |

## 4. Responsabilidades

| Integrante | Responsabilidad principal |
|---|---|
| Dantes Burgos | Gestión de destinos y creación/configuración de paquetes turísticos (HU-01 a HU-05, HU-12). |
| Damian Portiño | Registro, autenticación y flujo de reservas (HU-08 a HU-11). |
| Leandro Reyes | Costo y disponibilidad de paquetes, validaciones, controles de seguridad, auditoría y pruebas (HU-06, HU-07, HU-13 a HU-15). |

HU-15 (eventos de seguridad) se deja para el final del Sprint 2, después de que el flujo principal esté funcionando.

## 5. Definición de terminado

Una historia se considera terminada cuando:

- La funcionalidad cumple todos sus criterios de aceptación.
- Los datos se guardan o consultan correctamente cuando corresponde.
- Se probaron los casos válidos y al menos un caso inválido.
- Los errores se informan sin provocar una caída inesperada.
- El código fue revisado por el equipo y está integrado al proyecto.
