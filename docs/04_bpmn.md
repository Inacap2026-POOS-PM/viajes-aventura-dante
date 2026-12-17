# BPMN — Proceso de reserva de un paquete

Muestra cómo un cliente reserva un paquete turístico en Viajes Aventura: los pasos, las decisiones y quién hace cada uno.

![BPMN del proceso de reserva de un paquete](img/bpmn_reserva.png)

## Actores (carriles)

| Carril | Responsabilidad |
|---|---|
| Cliente | Elige el paquete, solicita la reserva, decide si busca otro y recibe la confirmación. |
| Agencia Viajes Aventura | Revisa la disponibilidad, informa el resultado, registra la reserva y envía la confirmación. |

## Flujo del proceso

1. El cliente elige un paquete y solicita la reserva.
2. La agencia revisa la disponibilidad.
3. Si el paquete **no está disponible**, la agencia lo informa y el cliente decide:
   - **Sí** busca otro paquete: vuelve a elegir.
   - **No** busca otro: el proceso termina sin reserva.
4. Si el paquete **está disponible**, la agencia registra la reserva y descuenta un cupo.
5. La agencia envía la confirmación, el cliente la recibe y el proceso termina con la reserva confirmada.

## Reglas del negocio

- Un paquete está disponible si el viaje no ha comenzado y quedan cupos.
- El registro de la reserva y el descuento del cupo se hacen juntos: las dos cosas o ninguna.
