# Requerimientos — Agencia de viajes Viajes Aventura

**Asignatura:** TI3021 — Programación Orientada a Objeto Seguro  
**Proyecto:** Viajes Aventura  
**Integrantes:** Dantes Burgos, Damian Portiño y Leandro Reyes

## 1. Propósito y alcance

Este documento especifica las funciones que debe ofrecer el sistema de Viajes Aventura y las condiciones de calidad y seguridad que debe cumplir. El sistema permitirá administrar destinos turísticos, crear paquetes, gestionar clientes y reservas, y proteger la información almacenada.

El alcance considera una primera versión desarrollada en Python, aplicando programación orientada a objetos y persistencia en una base de datos. La integración con pasarelas de pago, una aplicación móvil nativa y las notificaciones externas quedan fuera del alcance actual.

## 2. Requerimientos funcionales

| ID | Módulo | Descripción | Prioridad | Criterio de aceptación |
|---|---|---|---|---|
| RF-01 | Gestión de destinos | El sistema debe permitir registrar un destino turístico con nombre, descripción, país o ciudad, costo base y estado. | Alta | Al guardar un destino con los campos obligatorios válidos, este queda registrado y aparece al consultarlo. Si falta un campo obligatorio, el sistema informa el error y no lo guarda. |
| RF-02 | Gestión de destinos | El sistema debe permitir modificar la información de un destino existente. | Alta | Al editar un destino y guardar los cambios, al volver a consultarlo se muestran los nuevos valores. |
| RF-03 | Gestión de destinos | El sistema debe permitir eliminar un destino turístico. | Media | Al confirmar la eliminación de un destino que no está asociado a paquetes activos, deja de aparecer en el listado. Si tiene asociaciones que impiden eliminarlo, el sistema rechaza la operación e informa el motivo. |
| RF-04 | Gestión de destinos | El sistema debe permitir listar los destinos registrados y consultar los disponibles. | Alta | El listado muestra los destinos guardados y permite identificar cuáles están disponibles; al aplicar un filtro por nombre o ubicación, solo aparecen coincidencias. |
| RF-05 | Gestión de paquetes | El sistema debe permitir crear un paquete turístico seleccionando dos o más destinos registrados. | Alta | Al guardar un paquete con destinos existentes, el paquete queda registrado y muestra todos los destinos seleccionados. |
| RF-06 | Gestión de paquetes | El sistema debe permitir configurar las fechas, los cupos y el costo asociado a un paquete turístico. | Alta | El sistema acepta una fecha de inicio anterior a la fecha de término, cupos mayores que cero y un costo válido; rechaza fechas invertidas, cupos no positivos y costos negativos. |
| RF-07 | Gestión de paquetes | El sistema debe permitir consultar la disponibilidad de un paquete para un período determinado. | Alta | Al consultar un paquete, el sistema informa si está disponible según sus fechas y cupos; un paquete fuera de fecha o sin cupos se informa como no disponible. |
| RF-08 | Gestión de paquetes | El sistema debe permitir calcular el costo total de un paquete turístico según los destinos seleccionados y las reglas definidas. | Alta | Para un paquete de prueba con costos base conocidos, el total mostrado coincide con la suma de los costos aplicables. El sistema no permite confirmar un cálculo con valores negativos o faltantes. |
| RF-09 | Gestión de reservas | El sistema debe permitir registrar una cuenta de cliente con los datos mínimos requeridos. | Alta | Al completar los campos obligatorios con datos válidos, la cuenta queda registrada. El sistema rechaza campos obligatorios vacíos y una cuenta duplicada según el identificador definido (por ejemplo, correo). |
| RF-10 | Gestión de reservas | El sistema debe permitir autenticar a un usuario mediante sus credenciales. | Alta | Con credenciales correctas se permite el acceso; con contraseña incorrecta o usuario inexistente se deniega el acceso y se muestra un mensaje que no revela la contraseña almacenada. |
| RF-11 | Gestión de reservas | El sistema debe permitir que un cliente autenticado realice una reserva de un paquete disponible. | Alta | Un cliente autenticado puede solicitar un paquete con disponibilidad y recibe confirmación de la reserva; el sistema rechaza reservas de paquetes no disponibles. |
| RF-12 | Gestión de reservas | El sistema debe permitir almacenar cada reserva en la base de datos con cliente, paquete, fecha y estado. | Alta | Después de registrar una reserva, esta permanece disponible al cerrar y volver a iniciar el sistema, conservando sus datos asociados. |
| RF-13 | Gestión de reservas | El sistema debe permitir consultar el historial de reservas de un cliente. | Media | Al consultar el historial de un cliente, se muestran únicamente las reservas asociadas a ese cliente; el administrador puede consultar el historial según sus permisos. |
| RF-14 | Gestión del sistema | El sistema debe permitir validar los datos ingresados antes de procesarlos o almacenarlos. | Alta | Al enviar datos inválidos (por ejemplo, campos obligatorios vacíos, fechas incorrectas o valores negativos), el sistema muestra el campo con error y no guarda el registro. |
| RF-15 | Gestión del sistema | El sistema debe proteger las credenciales y los datos sensibles de los usuarios. | Alta | Al revisar la base de datos, las contraseñas no aparecen en texto plano; las funciones protegidas solo son accesibles después de una autenticación válida y según el rol. |
| RF-16 | Gestión del sistema | El sistema debe permitir registrar eventos relevantes de seguridad para una auditoría básica. | Media | Los intentos de inicio de sesión fallidos y las modificaciones críticas generan un registro con tipo de evento y fecha/hora, sin almacenar contraseñas. |

## 3. Requerimientos no funcionales

| ID | Atributo | Especificación | Prioridad | Cómo se verifica |
|---|---|---|---|---|
| RNF-01 | Seguridad | Las contraseñas se almacenarán usando un algoritmo de hash de contraseñas con salt, mediante una biblioteca reconocida; nunca en texto plano. | Alta | Revisar los registros de usuarios en la base de datos y comprobar que no contienen contraseñas legibles y que la verificación de contraseña funciona. |
| RNF-02 | Seguridad | Las entradas del usuario se validarán y los datos se consultarán/guardarán mediante mecanismos parametrizados del acceso a datos. | Alta | Ejecutar pruebas con campos vacíos, tipos incorrectos, caracteres especiales y cadenas de prueba de inyección; comprobar que no se altera la consulta ni se guardan datos inválidos. |
| RNF-03 | Seguridad | Las funciones administrativas estarán restringidas a usuarios con rol autorizado. | Alta | Iniciar sesión con un usuario cliente e intentar acceder a una función administrativa; el sistema debe denegar el acceso. Repetir con un administrador y comprobar el acceso permitido. |
| RNF-04 | Persistencia | Los destinos, paquetes, usuarios y reservas se almacenarán en una base de datos y mantendrán sus relaciones e integridad referencial. | Alta | Crear registros relacionados, cerrar y reiniciar la aplicación, y comprobar que los datos persisten. Intentar guardar una reserva con un cliente o paquete inexistente y comprobar que se rechaza. |
| RNF-05 | Confiabilidad | El sistema manejará errores de validación y fallos de acceso a datos de forma controlada, sin finalizar inesperadamente. | Alta | Provocar entradas inválidas y una condición de error de conexión; comprobar que se informa el problema y la aplicación continúa operativa cuando corresponda. |
| RNF-06 | Usabilidad | La interfaz deberá presentar opciones identificables y mensajes comprensibles para confirmar operaciones o explicar errores. | Media | Ejecutar un recorrido de prueba de registro, consulta y reserva; comprobar que cada operación muestra una respuesta clara y que los errores indican cómo corregir el dato. |
| RNF-07 | Arquitectura / Mantenibilidad | El código se organizará en clases y módulos con responsabilidades separadas, nombres descriptivos y principios de programación orientada a objetos. | Alta | Revisar la estructura del proyecto y comprobar que las responsabilidades de entidades, lógica de negocio, persistencia y presentación no están concentradas en un único módulo. |
| RNF-08 | Rendimiento | En el entorno local de desarrollo, las operaciones CRUD y consultas habituales deberán completarse en menos de 2 segundos con un conjunto de prueba de hasta 1.000 registros. | Media | Medir al menos cinco ejecuciones de cada operación con el conjunto de prueba y comprobar que cada operación normal cumple el límite establecido. |
| RNF-09 | Portabilidad | La aplicación deberá ejecutarse con Python 3.x en Windows, utilizando dependencias instalables desde repositorios oficiales. | Media | Instalar las dependencias en un entorno virtual limpio de Windows y ejecutar la aplicación y sus pruebas sin modificar el código fuente. |
| RNF-10 | Trazabilidad | Cada requerimiento funcional deberá vincularse con al menos un caso de uso, una historia de usuario y una prueba. | Media | Revisar las tablas de trazabilidad y comprobar que todos los RF tienen vínculos identificables en los documentos del proyecto. |
| RNF-11 | Calidad del código / Uso de IA | El código sugerido por herramientas de IA deberá ser revisado, probado y comprendido por el equipo antes de incorporarse. | Alta | Para cada fragmento relevante generado con IA, el equipo registra qué revisó, qué modificó y el resultado de las pruebas; ningún fragmento se incorpora sin revisión. |

## 4. Priorización

Se mantiene la priorización de la primera entrega:

- **Alta:** funciones necesarias para el funcionamiento principal y la seguridad mínima.
- **Media:** funciones que mejoran el control, la trazabilidad o la calidad y que pueden implementarse después del núcleo.
- **Baja:** funciones complementarias que no son necesarias para la primera versión.

| Prioridad | Requerimientos |
|---|---|
| Alta | RF-01, RF-02, RF-04, RF-05, RF-06, RF-07, RF-08, RF-09, RF-10, RF-11, RF-12, RF-14, RF-15, RNF-01, RNF-02, RNF-03, RNF-04, RNF-05, RNF-07, RNF-11 |
| Media | RF-03, RF-13, RF-16, RNF-06, RNF-08, RNF-09, RNF-10 |
| Baja | No se definieron requerimientos de prioridad baja para esta primera versión. |

## 5. Consideraciones

Los criterios de aceptación describen resultados que se pueden comprobar mediante pruebas. Los valores y reglas de negocio que todavía no estén definidos por la empresa (por ejemplo, campos exactos del cliente, reglas adicionales de precio o estados de reserva) deberán acordarse antes de implementar la funcionalidad correspondiente.
