"""Registro y consulta de eventos de seguridad (RF-16 · HU-15)."""
from datetime import datetime


def registrar_evento(conn, tipo, detalle, usuario=None):
    """Inserta un evento de seguridad usando una consulta parametrizada.

    Nunca debe recibir ni almacenar contraseñas (ni correctas ni incorrectas).
    """
    tipo_limpio = str(tipo).strip()
    detalle_limpio = str(detalle).strip()
    if not tipo_limpio:
        raise ValueError("El tipo de evento no puede estar vacío.")
    if not detalle_limpio:
        raise ValueError("El detalle del evento no puede estar vacío.")

    usuario_limpio = None
    if usuario is not None:
        texto_usuario = str(usuario).strip()
        usuario_limpio = texto_usuario or None

    fecha_hora = datetime.now().isoformat(timespec="seconds")

    with conn:
        cursor = conn.execute(
            """INSERT INTO eventos_seguridad (tipo, detalle, usuario, fecha_hora)
               VALUES (?, ?, ?, ?)""",
            (tipo_limpio, detalle_limpio, usuario_limpio, fecha_hora),
        )
    return cursor.lastrowid


def listar_eventos(conn, limite=20):
    """Devuelve los últimos eventos de seguridad, del más nuevo al más antiguo."""
    if not isinstance(limite, int) or limite < 1:
        raise ValueError("El límite debe ser un número entero mayor o igual a 1.")
    return conn.execute(
        """SELECT id, tipo, detalle, usuario, fecha_hora
           FROM eventos_seguridad
           ORDER BY fecha_hora DESC, id DESC
           LIMIT ?""",
        (limite,),
    ).fetchall()
