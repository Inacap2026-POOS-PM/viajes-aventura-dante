"""Viajes Aventura — Interfaz gráfica de escritorio (Tkinter / ttk).

Se conecta directamente a los módulos existentes en src/ (dominio, repositorios,
seguridad y auditoría) manteniendo intactas todas las reglas de validación (RF-14),
control de acceso por roles (RF-15) y registro de eventos sin contraseñas (RF-16).

No requiere librerías adicionales: tkinter forma parte de la biblioteca estándar.
Ejecutar desde la raíz del proyecto con:
    python interfaz.py
"""
from contextlib import redirect_stdout
from datetime import date
import io
import sys
import tkinter as tk
from tkinter import messagebox, ttk

from src import conexion as db_conexion
from src.dominio.destino import Destino
from src.dominio.paquete import Paquete
from src.repositorios.destino_repo import DestinoRepositorio
from src.repositorios.paquete_repo import PaqueteRepositorio
from src.repositorios.reserva_repo import ReservaRepositorio
from src.repositorios.usuario_repo import UsuarioRepositorio
from src.seguridad.auditoria import listar_eventos, registrar_evento
from src.seguridad.claves import LARGO_MINIMO
from src.seguridad.cuentas import crear_admin_inicial, iniciar_sesion, registrar_cliente


# ----------------------------------------------------------------- paleta visual
COLOR_NAVY = "#0F2942"
COLOR_NAVY_CLARO = "#183B5B"
COLOR_SIDEBAR = "#162C42"
COLOR_SIDEBAR_ACTIVO = "#0D9488"
COLOR_SIDEBAR_HOVER = "#213E5B"
COLOR_ACENTO = "#0D9488"
COLOR_ACENTO_HOVER = "#0F766E"
COLOR_AZUL = "#2563EB"
COLOR_AZUL_HOVER = "#1D4ED8"
COLOR_PELIGRO = "#DC2626"
COLOR_PELIGRO_HOVER = "#B91C1C"
COLOR_FONDO = "#F1F5F9"
COLOR_TARJETA = "#FFFFFF"
COLOR_BORDE = "#CBD5E1"
COLOR_TEXTO = "#0F172A"
COLOR_TEXTO_SUAVE = "#475569"
COLOR_EXITO_BG = "#DCFCE7"
COLOR_EXITO_FG = "#166534"
COLOR_ERROR_BG = "#FEE2E2"
COLOR_ERROR_FG = "#991B1B"
COLOR_AVISO_BG = "#FEF3C7"
COLOR_AVISO_FG = "#92400E"

FUENTE_TITULO = ("Segoe UI", 18, "bold")
FUENTE_SUBTITULO = ("Segoe UI", 12, "bold")
FUENTE_CUERPO = ("Segoe UI", 10)
FUENTE_PEQUENA = ("Segoe UI", 9)
FUENTE_BOTON = ("Segoe UI", 10, "bold")


# -------------------------------------------------------- utilidades de negocio
def formatear_pesos(valor):
    return f"${int(valor):,}".replace(",", ".")


def parsear_entero(texto, nombre_campo, minimo=1):
    limpio = str(texto).strip()
    if not limpio:
        raise ValueError(f"El campo «{nombre_campo}» no puede estar vacío.")
    try:
        valor = int(limpio)
    except ValueError:
        raise ValueError(f"El campo «{nombre_campo}» debe ser un número entero.") from None
    if valor < minimo:
        raise ValueError(f"El campo «{nombre_campo}» debe ser mayor o igual a {minimo}.")
    return valor


def parsear_texto(texto, nombre_campo):
    limpio = str(texto).strip()
    if not limpio:
        raise ValueError(f"El campo «{nombre_campo}» no puede estar vacío.")
    return limpio


def exigir_administrador(usuario):
    """Valida el rol dentro de cada acción protegida, no solo en la UI (RF-15)."""
    if usuario is None or usuario.rol != "administrador" or not usuario.puede_gestionar_destinos():
        raise PermissionError("Acceso denegado: solo un administrador puede realizar esta acción.")


def exigir_permiso_reserva(usuario):
    """Valida que el usuario pueda reservar o ver su historial (RF-15)."""
    if usuario is None or not usuario.puede_reservar():
        raise PermissionError("Acceso denegado: su rol no puede realizar reservas.")


def auditar_evento(tipo, detalle, usuario=None):
    """Registra un evento de seguridad en SQLite sin contraseñas (RF-16)."""
    conn = db_conexion.conectar()
    try:
        registrar_evento(conn, tipo, detalle, usuario=usuario)
    finally:
        conn.close()


def configurar_dpi():
    """Mejora la nitidez en pantallas Windows con escalado > 100%."""
    if sys.platform.startswith("win"):
        try:
            from ctypes import windll
            windll.shcore.SetProcessDpiAwareness(1)
        except Exception:
            pass


def configurar_estilos(root):
    style = ttk.Style(root)
    try:
        style.theme_use("clam")
    except tk.TclError:
        pass

    style.configure(".", font=FUENTE_CUERPO, foreground=COLOR_TEXTO)
    style.configure("TFrame", background=COLOR_FONDO)
    style.configure("Card.TFrame", background=COLOR_TARJETA, relief="flat")

    style.configure(
        "Primary.TButton",
        font=FUENTE_BOTON,
        background=COLOR_ACENTO,
        foreground="#FFFFFF",
        padding=(14, 7),
        borderwidth=0,
    )
    style.map(
        "Primary.TButton",
        background=[("active", COLOR_ACENTO_HOVER), ("disabled", "#94A3B8")],
        foreground=[("disabled", "#E2E8F0")],
    )

    style.configure(
        "Secondary.TButton",
        font=FUENTE_CUERPO,
        background="#E2E8F0",
        foreground=COLOR_TEXTO,
        padding=(12, 6),
        borderwidth=0,
    )
    style.map("Secondary.TButton", background=[("active", "#CBD5E1")])

    style.configure(
        "Blue.TButton",
        font=FUENTE_BOTON,
        background=COLOR_AZUL,
        foreground="#FFFFFF",
        padding=(12, 6),
        borderwidth=0,
    )
    style.map("Blue.TButton", background=[("active", COLOR_AZUL_HOVER)])

    style.configure(
        "Danger.TButton",
        font=FUENTE_BOTON,
        background=COLOR_PELIGRO,
        foreground="#FFFFFF",
        padding=(12, 6),
        borderwidth=0,
    )
    style.map("Danger.TButton", background=[("active", COLOR_PELIGRO_HOVER)])

    style.configure(
        "TEntry",
        padding=(8, 6),
        fieldbackground="#FFFFFF",
        bordercolor=COLOR_BORDE,
        lightcolor=COLOR_BORDE,
        darkcolor=COLOR_BORDE,
    )

    style.configure(
        "Treeview",
        font=FUENTE_CUERPO,
        rowheight=30,
        background="#FFFFFF",
        fieldbackground="#FFFFFF",
        foreground=COLOR_TEXTO,
        borderwidth=0,
    )
    style.configure(
        "Treeview.Heading",
        font=("Segoe UI", 9, "bold"),
        background="#E2E8F0",
        foreground=COLOR_NAVY,
        padding=(8, 8),
        relief="flat",
    )
    style.map("Treeview.Heading", background=[("active", "#CBD5E1")])
    style.map(
        "Treeview",
        background=[("selected", "#CCFBF1")],
        foreground=[("selected", COLOR_NAVY)],
    )


def centrar_ventana(ventana, ancho, alto, padre=None):
    ventana.update_idletasks()
    if padre is not None:
        x = padre.winfo_rootx() + max((padre.winfo_width() - ancho) // 2, 0)
        y = padre.winfo_rooty() + max((padre.winfo_height() - alto) // 2, 0)
    else:
        x = max((ventana.winfo_screenwidth() - ancho) // 2, 0)
        y = max((ventana.winfo_screenheight() - alto) // 2, 0)
    ventana.geometry(f"{ancho}x{alto}+{x}+{y}")


# ---------------------------------------------------- diálogos modales (admin)
class DialogoDestino(tk.Toplevel):
    """Formulario modal para crear o editar un destino turístico."""

    def __init__(self, padre, destino=None):
        super().__init__(padre)
        self.resultado = None
        self.destino_original = destino
        titulo = "Editar destino" if destino else "Nuevo destino"
        self.title(titulo)
        self.configure(background=COLOR_TARJETA)
        self.resizable(False, False)
        self.transient(padre)
        self.grab_set()

        contenedor = tk.Frame(self, bg=COLOR_TARJETA, padx=24, pady=20)
        contenedor.pack(fill="both", expand=True)

        tk.Label(contenedor, text=titulo, font=FUENTE_SUBTITULO, bg=COLOR_TARJETA, fg=COLOR_NAVY).grid(
            row=0, column=0, columnspan=2, sticky="w", pady=(0, 14)
        )

        tk.Label(contenedor, text="Nombre:", bg=COLOR_TARJETA, fg=COLOR_TEXTO_SUAVE).grid(
            row=1, column=0, sticky="w", pady=(0, 4)
        )
        self.entry_nombre = ttk.Entry(contenedor, width=38)
        self.entry_nombre.grid(row=2, column=0, columnspan=2, sticky="ew", pady=(0, 10))

        tk.Label(contenedor, text="País:", bg=COLOR_TARJETA, fg=COLOR_TEXTO_SUAVE).grid(
            row=3, column=0, sticky="w", pady=(0, 4)
        )
        self.entry_pais = ttk.Entry(contenedor, width=38)
        self.entry_pais.grid(row=4, column=0, columnspan=2, sticky="ew", pady=(0, 10))

        tk.Label(contenedor, text="Descripción:", bg=COLOR_TARJETA, fg=COLOR_TEXTO_SUAVE).grid(
            row=5, column=0, sticky="w", pady=(0, 4)
        )
        self.entry_desc = ttk.Entry(contenedor, width=38)
        self.entry_desc.grid(row=6, column=0, columnspan=2, sticky="ew", pady=(0, 10))

        tk.Label(contenedor, text="Precio en CLP (entero mayor a 0):", bg=COLOR_TARJETA, fg=COLOR_TEXTO_SUAVE).grid(
            row=7, column=0, sticky="w", pady=(0, 4)
        )
        self.entry_precio = ttk.Entry(contenedor, width=38)
        self.entry_precio.grid(row=8, column=0, columnspan=2, sticky="ew", pady=(0, 10))

        self.lbl_error = tk.Label(
            contenedor, text="", bg=COLOR_TARJETA, fg=COLOR_ERROR_FG,
            font=FUENTE_PEQUENA, wraplength=320, justify="left",
        )
        self.lbl_error.grid(row=9, column=0, columnspan=2, sticky="w", pady=(0, 10))

        if destino is not None:
            self.entry_nombre.insert(0, destino.nombre)
            self.entry_pais.insert(0, destino.pais)
            self.entry_desc.insert(0, destino.descripcion)
            self.entry_precio.insert(0, str(destino.precio))

        botones = tk.Frame(contenedor, bg=COLOR_TARJETA)
        botones.grid(row=10, column=0, columnspan=2, sticky="e", pady=(4, 0))
        ttk.Button(botones, text="Cancelar", style="Secondary.TButton", command=self.destroy).pack(
            side="left", padx=(0, 8)
        )
        ttk.Button(botones, text="Guardar", style="Primary.TButton", command=self._guardar).pack(side="left")

        self.bind("<Return>", lambda _e: self._guardar())
        self.bind("<Escape>", lambda _e: self.destroy())
        centrar_ventana(self, 400, 390, padre)
        self.entry_nombre.focus_set()

    def _guardar(self):
        try:
            nombre = parsear_texto(self.entry_nombre.get(), "Nombre")
            pais = parsear_texto(self.entry_pais.get(), "País")
            descripcion = parsear_texto(self.entry_desc.get(), "Descripción")
            precio = parsear_entero(self.entry_precio.get(), "Precio", minimo=1)
            destino_id = self.destino_original.id if self.destino_original else None
            self.resultado = Destino(nombre, pais, descripcion, precio, id=destino_id)
            self.destroy()
        except ValueError as error:
            self.lbl_error.config(text=str(error))


class DialogoPaquete(tk.Toplevel):
    """Formulario modal para crear un paquete turístico (mínimo 2 destinos)."""

    def __init__(self, padre, destinos_disponibles):
        super().__init__(padre)
        self.resultado = None
        self.destinos_disponibles = destinos_disponibles
        self.vars_destinos = []
        self.title("Nuevo paquete turístico")
        self.configure(background=COLOR_TARJETA)
        self.resizable(False, False)
        self.transient(padre)
        self.grab_set()

        contenedor = tk.Frame(self, bg=COLOR_TARJETA, padx=24, pady=20)
        contenedor.pack(fill="both", expand=True)

        tk.Label(contenedor, text="Crear paquete turístico", font=FUENTE_SUBTITULO,
                 bg=COLOR_TARJETA, fg=COLOR_NAVY).pack(anchor="w", pady=(0, 12))

        grid = tk.Frame(contenedor, bg=COLOR_TARJETA)
        grid.pack(fill="x")

        tk.Label(grid, text="Nombre del paquete:", bg=COLOR_TARJETA, fg=COLOR_TEXTO_SUAVE).grid(
            row=0, column=0, columnspan=2, sticky="w", pady=(0, 3)
        )
        self.entry_nombre = ttk.Entry(grid)
        self.entry_nombre.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(0, 10))

        tk.Label(grid, text="Fecha inicio (AAAA-MM-DD):", bg=COLOR_TARJETA, fg=COLOR_TEXTO_SUAVE).grid(
            row=2, column=0, sticky="w", padx=(0, 10), pady=(0, 3)
        )
        tk.Label(grid, text="Fecha término (AAAA-MM-DD):", bg=COLOR_TARJETA, fg=COLOR_TEXTO_SUAVE).grid(
            row=2, column=1, sticky="w", pady=(0, 3)
        )
        self.entry_inicio = ttk.Entry(grid, width=22)
        self.entry_inicio.grid(row=3, column=0, sticky="ew", padx=(0, 10), pady=(0, 10))
        self.entry_inicio.insert(0, date.today().isoformat())

        self.entry_termino = ttk.Entry(grid, width=22)
        self.entry_termino.grid(row=3, column=1, sticky="ew", pady=(0, 10))
        self.entry_termino.insert(0, date.today().isoformat())

        tk.Label(grid, text="Cupos disponibles:", bg=COLOR_TARJETA, fg=COLOR_TEXTO_SUAVE).grid(
            row=4, column=0, sticky="w", pady=(0, 3)
        )
        self.entry_cupos = ttk.Entry(grid, width=22)
        self.entry_cupos.grid(row=5, column=0, sticky="ew", padx=(0, 10), pady=(0, 12))
        self.entry_cupos.insert(0, "10")

        self.lbl_total = tk.Label(
            grid,
            text="Costo calculado: $0 (0 destinos)",
            bg="#CCFBF1",
            fg=COLOR_NAVY,
            font=("Segoe UI", 9, "bold"),
            padx=10,
            pady=6,
        )
        self.lbl_total.grid(row=5, column=1, sticky="ew", pady=(0, 12))

        grid.columnconfigure(0, weight=1)
        grid.columnconfigure(1, weight=1)

        tk.Label(
            contenedor,
            text="Seleccione al menos 2 destinos:",
            bg=COLOR_TARJETA,
            fg=COLOR_TEXTO_SUAVE,
        ).pack(anchor="w", pady=(0, 4))

        marco_lista = tk.Frame(contenedor, bg="#F8FAFC", highlightbackground=COLOR_BORDE, highlightthickness=1)
        marco_lista.pack(fill="both", expand=True)

        canvas = tk.Canvas(marco_lista, bg="#F8FAFC", highlightthickness=0, height=165)
        scrollbar = ttk.Scrollbar(marco_lista, orient="vertical", command=canvas.yview)
        interior = tk.Frame(canvas, bg="#F8FAFC", padx=8, pady=6)

        interior.bind("<Configure>", lambda _e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=interior, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        for dest in self.destinos_disponibles:
            var = tk.BooleanVar(value=False)
            self.vars_destinos.append((var, dest))
            texto = f"[{dest.id}] {dest.nombre} ({dest.pais}) — {formatear_pesos(dest.precio)}"
            cb = tk.Checkbutton(
                interior,
                text=texto,
                variable=var,
                command=self._actualizar_resumen,
                bg="#F8FAFC",
                activebackground="#F8FAFC",
                fg=COLOR_TEXTO,
                font=FUENTE_CUERPO,
                anchor="w",
            )
            cb.pack(fill="x", anchor="w", pady=2)

        self.lbl_error = tk.Label(
            contenedor, text="", bg=COLOR_TARJETA, fg=COLOR_ERROR_FG,
            font=FUENTE_PEQUENA, wraplength=440, justify="left",
        )
        self.lbl_error.pack(anchor="w", pady=(10, 6))

        botones = tk.Frame(contenedor, bg=COLOR_TARJETA)
        botones.pack(fill="x", pady=(4, 0))
        ttk.Button(botones, text="Guardar paquete", style="Primary.TButton", command=self._guardar).pack(
            side="right"
        )
        ttk.Button(botones, text="Cancelar", style="Secondary.TButton", command=self.destroy).pack(
            side="right", padx=(0, 8)
        )

        self.bind("<Escape>", lambda _e: self.destroy())
        centrar_ventana(self, 510, 540, padre)
        self.entry_nombre.focus_set()

    def _actualizar_resumen(self):
        elegidos = [d for var, d in self.vars_destinos if var.get()]
        total = sum(d.precio for d in elegidos)
        sufijo = "destino" if len(elegidos) == 1 else "destinos"
        self.lbl_total.config(text=f"Costo calculado: {formatear_pesos(total)} ({len(elegidos)} {sufijo})")

    def _guardar(self):
        try:
            nombre = parsear_texto(self.entry_nombre.get(), "Nombre del paquete")
            inicio = parsear_texto(self.entry_inicio.get(), "Fecha de inicio")
            termino = parsear_texto(self.entry_termino.get(), "Fecha de término")
            cupos = parsear_entero(self.entry_cupos.get(), "Cupos", minimo=1)
            elegidos = [d for var, d in self.vars_destinos if var.get()]
            paquete = Paquete(nombre, inicio, termino, cupos, destinos=elegidos)
            paquete.validar_para_crear()
            self.resultado = paquete
            self.destroy()
        except ValueError as error:
            self.lbl_error.config(text=str(error))


class DialogoDetallePaquete(tk.Toplevel):
    """Muestra el detalle completo de un paquete y el desglose de precios."""

    def __init__(self, padre, paquete):
        super().__init__(padre)
        self.title(f"Detalle del paquete #{paquete.id}")
        self.configure(background=COLOR_TARJETA)
        self.resizable(False, False)
        self.transient(padre)
        self.grab_set()

        contenedor = tk.Frame(self, bg=COLOR_TARJETA, padx=24, pady=20)
        contenedor.pack(fill="both", expand=True)

        tk.Label(contenedor, text=paquete.nombre, font=FUENTE_SUBTITULO,
                 bg=COLOR_TARJETA, fg=COLOR_NAVY).pack(anchor="w")

        disponible = paquete.esta_disponible()
        badge_bg = COLOR_EXITO_BG if disponible else COLOR_AVISO_BG
        badge_fg = COLOR_EXITO_FG if disponible else COLOR_AVISO_FG
        badge_txt = "DISPONIBLE" if disponible else "NO DISPONIBLE"

        tk.Label(
            contenedor, text=badge_txt, bg=badge_bg, fg=badge_fg,
            font=("Segoe UI", 8, "bold"), padx=8, pady=2,
        ).pack(anchor="w", pady=(6, 12))

        info = (
            f"Fechas:  {paquete.fecha_inicio}  al  {paquete.fecha_termino}\n"
            f"Cupos restantes:  {paquete.cupos}\n"
            f"Costo total (suma de destinos):  {formatear_pesos(paquete.calcular_costo())}"
        )
        tk.Label(contenedor, text=info, bg=COLOR_TARJETA, fg=COLOR_TEXTO, justify="left").pack(anchor="w")

        tk.Label(contenedor, text="Destinos incluidos:", font=("Segoe UI", 10, "bold"),
                 bg=COLOR_TARJETA, fg=COLOR_NAVY).pack(anchor="w", pady=(14, 6))

        marco = tk.Frame(contenedor, bg="#F8FAFC", highlightbackground=COLOR_BORDE, highlightthickness=1, padx=12, pady=8)
        marco.pack(fill="x")
        for d in paquete.destinos:
            fila = tk.Frame(marco, bg="#F8FAFC")
            fila.pack(fill="x", pady=2)
            tk.Label(fila, text=f"• {d.nombre} ({d.pais})", bg="#F8FAFC", fg=COLOR_TEXTO).pack(side="left")
            tk.Label(fila, text=formatear_pesos(d.precio), bg="#F8FAFC", fg=COLOR_TEXTO_SUAVE,
                     font=("Segoe UI", 9, "bold")).pack(side="right")

        ttk.Button(contenedor, text="Cerrar", style="Primary.TButton", command=self.destroy).pack(
            anchor="e", pady=(16, 0)
        )
        self.bind("<Escape>", lambda _e: self.destroy())
        centrar_ventana(self, 440, 340 + max(0, len(paquete.destinos) - 2) * 24, padre)


# ------------------------------------------------------ aplicación principal GUI
class ViajesAventuraApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Viajes Aventura — Sistema de Gestión")
        self.configure(background=COLOR_FONDO)
        self.minsize(980, 620)
        configurar_estilos(self)

        # Repositorios existentes
        self.destinos_repo = DestinoRepositorio()
        self.paquetes_repo = PaqueteRepositorio()
        self.usuarios_repo = UsuarioRepositorio()
        self.reservas_repo = ReservaRepositorio()

        self.usuario = None
        self.aviso_inicio = ""
        self.vista_actual = None
        self.botones_nav = {}
        self.cache_destinos = {}
        self.cache_paquetes = {}

        # Inicializa BD y cuenta admin definida en .env (captura avisos de consola)
        db_conexion.crear_tablas()
        buffer = io.StringIO()
        with redirect_stdout(buffer):
            crear_admin_inicial(self.usuarios_repo)
        self.aviso_inicio = buffer.getvalue().strip()

        centrar_ventana(self, 1080, 660)
        self.mostrar_login()

    # ------------------------------------------------- utilidades de navegación
    def _limpiar_raiz(self):
        for widget in self.winfo_children():
            widget.destroy()

    def _mostrar_mensaje_error(self, error):
        messagebox.showerror("Error", str(error), parent=self)

    # ------------------------------------------------------ vista autenticación
    def mostrar_login(self):
        self.usuario = None
        self._limpiar_raiz()

        fondo = tk.Frame(self, bg=COLOR_FONDO)
        fondo.pack(fill="both", expand=True)

        # Franja superior decorativa
        banner = tk.Frame(fondo, bg=COLOR_NAVY, height=130)
        banner.pack(fill="x")
        banner.pack_propagate(False)
        tk.Label(banner, text="VIAJES AVENTURA", font=("Segoe UI", 22, "bold"),
                 bg=COLOR_NAVY, fg="#FFFFFF").pack(pady=(30, 4))
        tk.Label(banner, text="Sistema de gestión de destinos, paquetes y reservas  ·  TI3021",
                 font=FUENTE_CUERPO, bg=COLOR_NAVY, fg="#CBD5E1").pack()

        tarjeta = tk.Frame(
            fondo, bg=COLOR_TARJETA, padx=34, pady=28,
            highlightbackground=COLOR_BORDE, highlightthickness=1,
        )
        tarjeta.place(relx=0.5, rely=0.56, anchor="center", width=440)

        # Selector Login / Registro
        self._modo_auth = tk.StringVar(value="login")
        tabs = tk.Frame(tarjeta, bg="#E2E8F0", padx=3, pady=3)
        tabs.pack(fill="x", pady=(0, 18))

        self.btn_tab_login = tk.Button(
            tabs, text="Iniciar sesión", font=FUENTE_BOTON, relief="flat", bd=0,
            cursor="hand2", pady=7, command=lambda: self._cambiar_modo_auth("login"),
        )
        self.btn_tab_login.pack(side="left", fill="x", expand=True)

        self.btn_tab_reg = tk.Button(
            tabs, text="Registrarse", font=FUENTE_BOTON, relief="flat", bd=0,
            cursor="hand2", pady=7, command=lambda: self._cambiar_modo_auth("registro"),
        )
        self.btn_tab_reg.pack(side="left", fill="x", expand=True)

        self.frame_form_auth = tk.Frame(tarjeta, bg=COLOR_TARJETA)
        self.frame_form_auth.pack(fill="x")

        self.lbl_auth_msg = tk.Label(
            tarjeta, text="", bg=COLOR_TARJETA, font=FUENTE_PEQUENA,
            wraplength=360, justify="left", pady=6, padx=10,
        )
        self.lbl_auth_msg.pack(fill="x", pady=(10, 0))
        self.lbl_auth_msg.pack_forget()

        if self.aviso_inicio:
            aviso = tk.Label(
                fondo, text=self.aviso_inicio, bg=COLOR_AVISO_BG, fg=COLOR_AVISO_FG,
                font=FUENTE_PEQUENA, padx=14, pady=8, wraplength=680,
            )
            aviso.pack(side="bottom", fill="x")

        self._cambiar_modo_auth("login")

    def _notificar_auth(self, texto, tipo="error"):
        bg = COLOR_EXITO_BG if tipo == "exito" else COLOR_ERROR_BG
        fg = COLOR_EXITO_FG if tipo == "exito" else COLOR_ERROR_FG
        self.lbl_auth_msg.config(text=texto, bg=bg, fg=fg)
        self.lbl_auth_msg.pack(fill="x", pady=(10, 0))

    def _cambiar_modo_auth(self, modo):
        self._modo_auth.set(modo)
        self.lbl_auth_msg.pack_forget()
        for w in self.frame_form_auth.winfo_children():
            w.destroy()

        if modo == "login":
            self.btn_tab_login.config(bg=COLOR_TARJETA, fg=COLOR_NAVY)
            self.btn_tab_reg.config(bg="#E2E8F0", fg=COLOR_TEXTO_SUAVE)
            self._construir_form_login()
        else:
            self.btn_tab_login.config(bg="#E2E8F0", fg=COLOR_TEXTO_SUAVE)
            self.btn_tab_reg.config(bg=COLOR_TARJETA, fg=COLOR_NAVY)
            self._construir_form_registro()

    def _construir_form_login(self):
        f = self.frame_form_auth
        tk.Label(f, text="Correo electrónico", bg=COLOR_TARJETA, fg=COLOR_TEXTO_SUAVE).pack(anchor="w")
        self.login_correo = ttk.Entry(f)
        self.login_correo.pack(fill="x", pady=(3, 12))

        tk.Label(f, text="Contraseña", bg=COLOR_TARJETA, fg=COLOR_TEXTO_SUAVE).pack(anchor="w")
        self.login_clave = ttk.Entry(f, show="•")
        self.login_clave.pack(fill="x", pady=(3, 6))

        mostrar = tk.BooleanVar(value=False)
        tk.Checkbutton(
            f, text="Mostrar contraseña", variable=mostrar,
            command=lambda: self.login_clave.config(show="" if mostrar.get() else "•"),
            bg=COLOR_TARJETA, activebackground=COLOR_TARJETA, fg=COLOR_TEXTO_SUAVE,
            font=FUENTE_PEQUENA,
        ).pack(anchor="w", pady=(0, 14))

        ttk.Button(f, text="Ingresar", style="Primary.TButton", command=self._accion_login).pack(fill="x")
        self.login_correo.bind("<Return>", lambda _e: self.login_clave.focus_set())
        self.login_clave.bind("<Return>", lambda _e: self._accion_login())
        self.login_correo.focus_set()

    def _construir_form_registro(self):
        f = self.frame_form_auth
        tk.Label(f, text="Nombre completo", bg=COLOR_TARJETA, fg=COLOR_TEXTO_SUAVE).pack(anchor="w")
        self.reg_nombre = ttk.Entry(f)
        self.reg_nombre.pack(fill="x", pady=(2, 8))

        tk.Label(f, text="Correo electrónico", bg=COLOR_TARJETA, fg=COLOR_TEXTO_SUAVE).pack(anchor="w")
        self.reg_correo = ttk.Entry(f)
        self.reg_correo.pack(fill="x", pady=(2, 8))

        tk.Label(f, text=f"Contraseña (mínimo {LARGO_MINIMO} caracteres)", bg=COLOR_TARJETA,
                 fg=COLOR_TEXTO_SUAVE).pack(anchor="w")
        self.reg_clave = ttk.Entry(f, show="•")
        self.reg_clave.pack(fill="x", pady=(2, 8))

        tk.Label(f, text="Repita la contraseña", bg=COLOR_TARJETA, fg=COLOR_TEXTO_SUAVE).pack(anchor="w")
        self.reg_clave2 = ttk.Entry(f, show="•")
        self.reg_clave2.pack(fill="x", pady=(2, 14))

        ttk.Button(f, text="Crear cuenta de cliente", style="Primary.TButton",
                   command=self._accion_registro).pack(fill="x")
        self.reg_clave2.bind("<Return>", lambda _e: self._accion_registro())
        self.reg_nombre.focus_set()

    def _accion_login(self):
        correo = self.login_correo.get().strip()
        clave = self.login_clave.get()
        if not correo or not clave:
            self._notificar_auth("Debe ingresar su correo y su contraseña.")
            return
        usuario = iniciar_sesion(self.usuarios_repo, correo, clave)
        self.login_clave.delete(0, "end")  # nunca mantener la clave en el campo
        if usuario is None:
            # Mismo mensaje genérico si falla correo o contraseña (RF-10)
            self._notificar_auth("Correo o contraseña incorrectos.")
            return
        self.usuario = usuario
        self.mostrar_panel_principal()

    def _accion_registro(self):
        nombre = self.reg_nombre.get().strip()
        correo = self.reg_correo.get().strip()
        clave = self.reg_clave.get()
        clave2 = self.reg_clave2.get()
        try:
            nombre = parsear_texto(nombre, "Nombre")
            correo = parsear_texto(correo, "Correo")
            if clave != clave2:
                raise ValueError("Las contraseñas no coinciden.")
            registrar_cliente(self.usuarios_repo, nombre, correo, clave)
        except ValueError as error:
            self._notificar_auth(str(error))
            return
        self._cambiar_modo_auth("login")
        self.login_correo.insert(0, correo.lower())
        self._notificar_auth("Cuenta creada con éxito. Ya puede iniciar sesión.", tipo="exito")

    # ------------------------------------------------- panel principal con RBAC
    def mostrar_panel_principal(self):
        self._limpiar_raiz()
        u = self.usuario

        # Barra superior
        header = tk.Frame(self, bg=COLOR_NAVY, height=62, padx=20)
        header.pack(fill="x")
        header.pack_propagate(False)

        tk.Label(header, text="VIAJES AVENTURA", font=("Segoe UI", 14, "bold"),
                 bg=COLOR_NAVY, fg="#FFFFFF").pack(side="left")

        btn_salir = tk.Button(
            header, text="Cerrar sesión", font=("Segoe UI", 9, "bold"),
            bg=COLOR_NAVY_CLARO, fg="#FFFFFF", activebackground=COLOR_PELIGRO,
            activeforeground="#FFFFFF", relief="flat", bd=0, padx=14, pady=6,
            cursor="hand2", command=self.mostrar_login,
        )
        btn_salir.pack(side="right", pady=14)

        color_rol = "#0D9488" if u.rol == "administrador" else "#2563EB"
        tk.Label(
            header, text=u.rol.upper(), font=("Segoe UI", 8, "bold"),
            bg=color_rol, fg="#FFFFFF", padx=10, pady=4,
        ).pack(side="right", padx=(10, 14))

        tk.Label(
            header, text=f"{u.nombre} ({u.correo})", font=FUENTE_CUERPO,
            bg=COLOR_NAVY, fg="#E2E8F0",
        ).pack(side="right")

        # Cuerpo: sidebar + contenido
        cuerpo = tk.Frame(self, bg=COLOR_FONDO)
        cuerpo.pack(fill="both", expand=True)

        sidebar = tk.Frame(cuerpo, bg=COLOR_SIDEBAR, width=220, pady=18)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        tk.Label(sidebar, text="NAVEGACIÓN", font=("Segoe UI", 8, "bold"),
                 bg=COLOR_SIDEBAR, fg="#94A3B8", padx=20).pack(anchor="w", pady=(0, 8))

        self.botones_nav = {}
        secciones = [
            ("destinos", "  Destinos"),
            ("paquetes", "  Paquetes"),
        ]
        # Menú filtrado según permisos del rol (RF-15)
        if u.rol == "administrador" and u.puede_gestionar_destinos():
            secciones.append(("auditoria", "  Eventos de seguridad"))
        if u.puede_reservar():
            secciones.append(("reservas", "  Mis reservas"))

        for clave, etiqueta in secciones:
            btn = tk.Button(
                sidebar, text=etiqueta, anchor="w", font=("Segoe UI", 10, "bold"),
                bg=COLOR_SIDEBAR, fg="#E2E8F0", activebackground=COLOR_SIDEBAR_HOVER,
                activeforeground="#FFFFFF", relief="flat", bd=0, padx=18, pady=11,
                cursor="hand2", command=lambda c=clave: self.mostrar_seccion(c),
            )
            btn.pack(fill="x", pady=2)
            self.botones_nav[clave] = btn

        self.contenedor_contenido = tk.Frame(cuerpo, bg=COLOR_FONDO, padx=24, pady=20)
        self.contenedor_contenido.pack(side="left", fill="both", expand=True)

        self.mostrar_seccion("destinos")

    def mostrar_seccion(self, clave):
        self.vista_actual = clave
        for k, btn in self.botones_nav.items():
            if k == clave:
                btn.config(bg=COLOR_SIDEBAR_ACTIVO, fg="#FFFFFF")
            else:
                btn.config(bg=COLOR_SIDEBAR, fg="#E2E8F0")

        for w in self.contenedor_contenido.winfo_children():
            w.destroy()

        if clave == "destinos":
            self._vista_destinos()
        elif clave == "paquetes":
            self._vista_paquetes()
        elif clave == "auditoria":
            self._vista_auditoria()
        elif clave == "reservas":
            self._vista_reservas()

    def _crear_tarjeta_kpi(self, padre, titulo, valor, color_borde):
        card = tk.Frame(padre, bg=COLOR_TARJETA, padx=18, pady=12,
                        highlightbackground=COLOR_BORDE, highlightthickness=1)
        barra = tk.Frame(card, bg=color_borde, width=4)
        barra.pack(side="left", fill="y", padx=(0, 12))
        textos = tk.Frame(card, bg=COLOR_TARJETA)
        textos.pack(side="left", fill="both", expand=True)
        tk.Label(textos, text=titulo, font=FUENTE_PEQUENA, bg=COLOR_TARJETA,
                 fg=COLOR_TEXTO_SUAVE).pack(anchor="w")
        lbl_val = tk.Label(textos, text=str(valor), font=("Segoe UI", 16, "bold"),
                           bg=COLOR_TARJETA, fg=COLOR_NAVY)
        lbl_val.pack(anchor="w")
        return card, lbl_val

    # ----------------------------------------------------------- vista destinos
    def _vista_destinos(self):
        es_admin = self.usuario.rol == "administrador" and self.usuario.puede_gestionar_destinos()
        cc = self.contenedor_contenido

        cab = tk.Frame(cc, bg=COLOR_FONDO)
        cab.pack(fill="x", pady=(0, 14))
        tk.Label(cab, text="Catálogo de destinos", font=FUENTE_TITULO,
                 bg=COLOR_FONDO, fg=COLOR_NAVY).pack(side="left")

        if es_admin:
            ttk.Button(cab, text="+ Nuevo destino", style="Primary.TButton",
                       command=self._agregar_destino).pack(side="right")

        # KPIs rápidos
        kpis = tk.Frame(cc, bg=COLOR_FONDO)
        kpis.pack(fill="x", pady=(0, 14))
        c1, self.kpi_dest = self._crear_tarjeta_kpi(kpis, "Destinos registrados", 0, COLOR_ACENTO)
        c1.pack(side="left", fill="x", expand=True, padx=(0, 10))
        c2, self.kpi_paq_disp = self._crear_tarjeta_kpi(kpis, "Paquetes disponibles", 0, COLOR_AZUL)
        c2.pack(side="left", fill="x", expand=True, padx=(0, 10 if self.usuario.puede_reservar() else 0))
        if self.usuario.puede_reservar():
            c3, self.kpi_res = self._crear_tarjeta_kpi(kpis, "Mis reservas", 0, "#7C3AED")
            c3.pack(side="left", fill="x", expand=True)

        # Barra de filtro y tarjeta de tabla
        card = tk.Frame(cc, bg=COLOR_TARJETA, padx=18, pady=16,
                        highlightbackground=COLOR_BORDE, highlightthickness=1)
        card.pack(fill="both", expand=True)

        barra_filtro = tk.Frame(card, bg=COLOR_TARJETA)
        barra_filtro.pack(fill="x", pady=(0, 12))

        tk.Label(barra_filtro, text="Buscar por nombre o país:", bg=COLOR_TARJETA,
                 fg=COLOR_TEXTO_SUAVE).pack(side="left", padx=(0, 8))
        self.entry_filtro_dest = ttk.Entry(barra_filtro, width=32)
        self.entry_filtro_dest.pack(side="left", padx=(0, 8))
        self.entry_filtro_dest.bind("<KeyRelease>", lambda _e: self._cargar_destinos())

        ttk.Button(barra_filtro, text="Limpiar", style="Secondary.TButton",
                   command=self._limpiar_filtro_dest).pack(side="left")

        if es_admin:
            ttk.Button(barra_filtro, text="Eliminar", style="Danger.TButton",
                       command=self._eliminar_destino).pack(side="right")
            ttk.Button(barra_filtro, text="Editar", style="Blue.TButton",
                       command=self._editar_destino).pack(side="right", padx=(0, 8))

        cols = ("id", "nombre", "pais", "descripcion", "precio")
        marco_tabla = tk.Frame(card, bg=COLOR_TARJETA)
        marco_tabla.pack(fill="both", expand=True)

        self.tree_dest = ttk.Treeview(marco_tabla, columns=cols, show="headings", selectmode="browse")
        self.tree_dest.heading("id", text="ID")
        self.tree_dest.heading("nombre", text="Nombre")
        self.tree_dest.heading("pais", text="País")
        self.tree_dest.heading("descripcion", text="Descripción")
        self.tree_dest.heading("precio", text="Precio (CLP)")

        self.tree_dest.column("id", width=55, anchor="center")
        self.tree_dest.column("nombre", width=180)
        self.tree_dest.column("pais", width=120)
        self.tree_dest.column("descripcion", width=310)
        self.tree_dest.column("precio", width=120, anchor="e")

        scroll = ttk.Scrollbar(marco_tabla, orient="vertical", command=self.tree_dest.yview)
        self.tree_dest.configure(yscrollcommand=scroll.set)
        self.tree_dest.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")

        self.lbl_estado_dest = tk.Label(card, text="", bg=COLOR_TARJETA, fg=COLOR_TEXTO_SUAVE,
                                        font=FUENTE_PEQUENA, anchor="w")
        self.lbl_estado_dest.pack(fill="x", pady=(8, 0))

        self._cargar_destinos()

    def _limpiar_filtro_dest(self):
        self.entry_filtro_dest.delete(0, "end")
        self._cargar_destinos()

    def _cargar_destinos(self):
        filtro = self.entry_filtro_dest.get().strip() if hasattr(self, "entry_filtro_dest") else ""
        lista = self.destinos_repo.listar(filtro)
        self.cache_destinos = {d.id: d for d in lista}

        for item in self.tree_dest.get_children():
            self.tree_dest.delete(item)
        for d in lista:
            self.tree_dest.insert(
                "", "end", iid=str(d.id),
                values=(d.id, d.nombre, d.pais, d.descripcion, formatear_pesos(d.precio)),
            )

        todos = self.destinos_repo.listar()
        paq_disp = sum(1 for p in self.paquetes_repo.listar() if p.esta_disponible())
        self.kpi_dest.config(text=len(todos))
        self.kpi_paq_disp.config(text=paq_disp)
        if self.usuario.puede_reservar() and hasattr(self, "kpi_res"):
            self.kpi_res.config(text=len(self.reservas_repo.historial(self.usuario)))

        self.lbl_estado_dest.config(
            text=f"Mostrando {len(lista)} destino(s)." if lista else "No hay destinos para mostrar."
        )

    def _destino_seleccionado(self):
        sel = self.tree_dest.selection()
        if not sel:
            messagebox.showinfo("Selección", "Primero seleccione un destino de la tabla.", parent=self)
            return None
        return self.cache_destinos.get(int(sel[0]))

    def _agregar_destino(self):
        try:
            exigir_administrador(self.usuario)
            dialogo = DialogoDestino(self)
            self.wait_window(dialogo)
            if dialogo.resultado is None:
                return
            destino = self.destinos_repo.crear(dialogo.resultado)
            auditar_evento(
                "CREAR_DESTINO",
                f"Se creó el destino «{destino.nombre}» (id={destino.id}, país={destino.pais}).",
                usuario=self.usuario.correo,
            )
            self._cargar_destinos()
            messagebox.showinfo("Éxito", f"Destino guardado con id {destino.id}.", parent=self)
        except (ValueError, PermissionError) as error:
            self._mostrar_mensaje_error(error)

    def _editar_destino(self):
        try:
            exigir_administrador(self.usuario)
            actual = self._destino_seleccionado()
            if actual is None:
                return
            dialogo = DialogoDestino(self, destino=actual)
            self.wait_window(dialogo)
            if dialogo.resultado is None:
                return
            self.destinos_repo.actualizar(dialogo.resultado)
            self._cargar_destinos()
            messagebox.showinfo("Éxito", "Destino actualizado correctamente.", parent=self)
        except (ValueError, PermissionError) as error:
            self._mostrar_mensaje_error(error)

    def _eliminar_destino(self):
        try:
            exigir_administrador(self.usuario)
            actual = self._destino_seleccionado()
            if actual is None:
                return
            if not messagebox.askyesno(
                "Confirmar eliminación",
                f"¿Eliminar el destino «{actual.nombre}» ({actual.pais})?",
                parent=self,
            ):
                return
            self.destinos_repo.eliminar(actual.id)
            auditar_evento(
                "ELIMINAR_DESTINO",
                f"Se eliminó el destino «{actual.nombre}» (id={actual.id}).",
                usuario=self.usuario.correo,
            )
            self._cargar_destinos()
            messagebox.showinfo("Éxito", "Destino eliminado.", parent=self)
        except (ValueError, PermissionError) as error:
            self._mostrar_mensaje_error(error)

    # ----------------------------------------------------------- vista paquetes
    def _vista_paquetes(self):
        es_admin = self.usuario.rol == "administrador" and self.usuario.puede_gestionar_destinos()
        puede_res = self.usuario.puede_reservar()
        cc = self.contenedor_contenido

        cab = tk.Frame(cc, bg=COLOR_FONDO)
        cab.pack(fill="x", pady=(0, 14))
        tk.Label(cab, text="Paquetes turísticos", font=FUENTE_TITULO,
                 bg=COLOR_FONDO, fg=COLOR_NAVY).pack(side="left")

        if es_admin:
            ttk.Button(cab, text="+ Crear paquete", style="Primary.TButton",
                       command=self._crear_paquete).pack(side="right")

        card = tk.Frame(cc, bg=COLOR_TARJETA, padx=18, pady=16,
                        highlightbackground=COLOR_BORDE, highlightthickness=1)
        card.pack(fill="both", expand=True)

        barra = tk.Frame(card, bg=COLOR_TARJETA)
        barra.pack(fill="x", pady=(0, 12))
        tk.Label(barra, text="Doble clic en un paquete para ver el desglose de destinos.",
                 bg=COLOR_TARJETA, fg=COLOR_TEXTO_SUAVE, font=FUENTE_PEQUENA).pack(side="left")

        if puede_res:
            ttk.Button(barra, text="Reservar paquete", style="Primary.TButton",
                       command=self._reservar_paquete).pack(side="right")
        ttk.Button(barra, text="Ver detalle", style="Secondary.TButton",
                   command=self._ver_detalle_paquete).pack(side="right", padx=(0, 8))

        cols = ("id", "nombre", "fechas", "cupos", "costo", "estado", "destinos")
        marco = tk.Frame(card, bg=COLOR_TARJETA)
        marco.pack(fill="both", expand=True)

        self.tree_paq = ttk.Treeview(marco, columns=cols, show="headings", selectmode="browse")
        self.tree_paq.heading("id", text="ID")
        self.tree_paq.heading("nombre", text="Nombre")
        self.tree_paq.heading("fechas", text="Fechas")
        self.tree_paq.heading("cupos", text="Cupos")
        self.tree_paq.heading("costo", text="Costo (CLP)")
        self.tree_paq.heading("estado", text="Estado")
        self.tree_paq.heading("destinos", text="Destinos incluidos")

        self.tree_paq.column("id", width=48, anchor="center")
        self.tree_paq.column("nombre", width=155)
        self.tree_paq.column("fechas", width=165, anchor="center")
        self.tree_paq.column("cupos", width=65, anchor="center")
        self.tree_paq.column("costo", width=105, anchor="e")
        self.tree_paq.column("estado", width=105, anchor="center")
        self.tree_paq.column("destinos", width=210)

        self.tree_paq.tag_configure("no_disp", foreground="#9A3412", background="#FFF7ED")
        self.tree_paq.bind("<Double-1>", lambda _e: self._ver_detalle_paquete())

        scroll = ttk.Scrollbar(marco, orient="vertical", command=self.tree_paq.yview)
        self.tree_paq.configure(yscrollcommand=scroll.set)
        self.tree_paq.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")

        self.lbl_estado_paq = tk.Label(card, text="", bg=COLOR_TARJETA, fg=COLOR_TEXTO_SUAVE,
                                       font=FUENTE_PEQUENA, anchor="w")
        self.lbl_estado_paq.pack(fill="x", pady=(8, 0))

        self._cargar_paquetes()

    def _cargar_paquetes(self):
        lista = self.paquetes_repo.listar()
        self.cache_paquetes = {p.id: p for p in lista}

        for item in self.tree_paq.get_children():
            self.tree_paq.delete(item)
        for p in lista:
            disp = p.esta_disponible()
            estado = "Disponible" if disp else "No disponible"
            nombres = ", ".join(d.nombre for d in p.destinos)
            tags = () if disp else ("no_disp",)
            self.tree_paq.insert(
                "", "end", iid=str(p.id), tags=tags,
                values=(
                    p.id,
                    p.nombre,
                    f"{p.fecha_inicio} → {p.fecha_termino}",
                    p.cupos,
                    formatear_pesos(p.calcular_costo()),
                    estado,
                    nombres,
                ),
            )

        self.lbl_estado_paq.config(
            text=f"Total: {len(lista)} paquete(s) registrado(s)." if lista else "No hay paquetes registrados."
        )

    def _paquete_seleccionado(self):
        sel = self.tree_paq.selection()
        if not sel:
            messagebox.showinfo("Selección", "Primero seleccione un paquete de la tabla.", parent=self)
            return None
        return self.cache_paquetes.get(int(sel[0]))

    def _ver_detalle_paquete(self):
        paquete = self._paquete_seleccionado()
        if paquete is not None:
            DialogoDetallePaquete(self, paquete)

    def _crear_paquete(self):
        try:
            exigir_administrador(self.usuario)
            disponibles = self.destinos_repo.listar()
            if len(disponibles) < Paquete.MIN_DESTINOS:
                raise ValueError(
                    f"Debe registrar al menos {Paquete.MIN_DESTINOS} destinos antes de crear un paquete."
                )
            dialogo = DialogoPaquete(self, disponibles)
            self.wait_window(dialogo)
            if dialogo.resultado is None:
                return
            paquete = self.paquetes_repo.crear(dialogo.resultado)
            auditar_evento(
                "CREAR_PAQUETE",
                f"Se creó el paquete «{paquete.nombre}» (id={paquete.id}, cupos={paquete.cupos}).",
                usuario=self.usuario.correo,
            )
            self._cargar_paquetes()
            messagebox.showinfo(
                "Éxito",
                f"Paquete «{paquete.nombre}» guardado.\n"
                f"Costo calculado: {formatear_pesos(paquete.calcular_costo())}",
                parent=self,
            )
        except (ValueError, PermissionError) as error:
            self._mostrar_mensaje_error(error)

    def _reservar_paquete(self):
        try:
            exigir_permiso_reserva(self.usuario)
            seleccion = self._paquete_seleccionado()
            if seleccion is None:
                return
            # Recarga desde BD para verificar cupos actuales
            paquete = self.paquetes_repo.buscar(seleccion.id)
            if paquete is None:
                raise ValueError("El paquete ya no existe.")
            if not messagebox.askyesno(
                "Confirmar reserva",
                f"¿Confirmar la reserva del paquete «{paquete.nombre}»?\n\n"
                f"Fechas: {paquete.fecha_inicio} al {paquete.fecha_termino}\n"
                f"Costo total: {formatear_pesos(paquete.calcular_costo())}",
                parent=self,
            ):
                return
            reserva = self.reservas_repo.reservar(self.usuario, paquete)
            self._cargar_paquetes()
            messagebox.showinfo(
                "Reserva confirmada",
                f"Su reserva quedó confirmada con el número #{reserva.id}.",
                parent=self,
            )
        except (ValueError, PermissionError) as error:
            self._mostrar_mensaje_error(error)

    # ------------------------------------------------------- vista mis reservas
    def _vista_reservas(self):
        try:
            exigir_permiso_reserva(self.usuario)
        except PermissionError as error:
            self._mostrar_mensaje_error(error)
            return

        cc = self.contenedor_contenido
        cab = tk.Frame(cc, bg=COLOR_FONDO)
        cab.pack(fill="x", pady=(0, 14))
        tk.Label(cab, text="Mis reservas", font=FUENTE_TITULO,
                 bg=COLOR_FONDO, fg=COLOR_NAVY).pack(side="left")
        ttk.Button(cab, text="Actualizar", style="Secondary.TButton",
                   command=self._cargar_reservas).pack(side="right")

        card = tk.Frame(cc, bg=COLOR_TARJETA, padx=18, pady=16,
                        highlightbackground=COLOR_BORDE, highlightthickness=1)
        card.pack(fill="both", expand=True)

        cols = ("id", "paquete", "viaje", "costo", "fecha_reserva", "estado")
        marco = tk.Frame(card, bg=COLOR_TARJETA)
        marco.pack(fill="both", expand=True)

        self.tree_res = ttk.Treeview(marco, columns=cols, show="headings", selectmode="browse")
        self.tree_res.heading("id", text="N°")
        self.tree_res.heading("paquete", text="Paquete")
        self.tree_res.heading("viaje", text="Inicio viaje")
        self.tree_res.heading("costo", text="Costo (CLP)")
        self.tree_res.heading("fecha_reserva", text="Fecha reserva")
        self.tree_res.heading("estado", text="Estado")

        self.tree_res.column("id", width=60, anchor="center")
        self.tree_res.column("paquete", width=210)
        self.tree_res.column("viaje", width=110, anchor="center")
        self.tree_res.column("costo", width=115, anchor="e")
        self.tree_res.column("fecha_reserva", width=165, anchor="center")
        self.tree_res.column("estado", width=110, anchor="center")

        scroll = ttk.Scrollbar(marco, orient="vertical", command=self.tree_res.yview)
        self.tree_res.configure(yscrollcommand=scroll.set)
        self.tree_res.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")

        self.lbl_estado_res = tk.Label(card, text="", bg=COLOR_TARJETA, fg=COLOR_TEXTO_SUAVE,
                                       font=FUENTE_PEQUENA, anchor="w")
        self.lbl_estado_res.pack(fill="x", pady=(8, 0))

        self._cargar_reservas()

    def _cargar_reservas(self):
        try:
            exigir_permiso_reserva(self.usuario)
            lista = self.reservas_repo.historial(self.usuario)
        except PermissionError as error:
            self._mostrar_mensaje_error(error)
            return

        for item in self.tree_res.get_children():
            self.tree_res.delete(item)
        for r in lista:
            nombre_p = r.paquete.nombre if r.paquete else "(paquete no disponible)"
            viaje = str(r.paquete.fecha_inicio) if r.paquete else "-"
            costo = formatear_pesos(r.paquete.calcular_costo()) if r.paquete else "-"
            self.tree_res.insert(
                "", "end", iid=str(r.id),
                values=(r.id, nombre_p, viaje, costo, r.fecha, r.estado.capitalize()),
            )
        self.lbl_estado_res.config(
            text=f"Total: {len(lista)} reserva(s) asociada(s) a su cuenta." if lista else "Todavía no tiene reservas."
        )

    # ------------------------------------------------- vista auditoría (admin)
    def _vista_auditoria(self):
        try:
            exigir_administrador(self.usuario)
        except PermissionError as error:
            self._mostrar_mensaje_error(error)
            return

        cc = self.contenedor_contenido
        cab = tk.Frame(cc, bg=COLOR_FONDO)
        cab.pack(fill="x", pady=(0, 14))
        tk.Label(cab, text="Eventos de seguridad", font=FUENTE_TITULO,
                 bg=COLOR_FONDO, fg=COLOR_NAVY).pack(side="left")
        ttk.Button(cab, text="Actualizar", style="Primary.TButton",
                   command=self._cargar_eventos).pack(side="right")

        card = tk.Frame(cc, bg=COLOR_TARJETA, padx=18, pady=16,
                        highlightbackground=COLOR_BORDE, highlightthickness=1)
        card.pack(fill="both", expand=True)

        tk.Label(
            card,
            text="Últimos 20 eventos ordenados del más reciente al más antiguo. No se almacenan contraseñas (RF-16).",
            bg=COLOR_TARJETA, fg=COLOR_TEXTO_SUAVE, font=FUENTE_PEQUENA,
        ).pack(anchor="w", pady=(0, 10))

        cols = ("id", "fecha", "tipo", "usuario", "detalle")
        marco = tk.Frame(card, bg=COLOR_TARJETA)
        marco.pack(fill="both", expand=True)

        self.tree_aud = ttk.Treeview(marco, columns=cols, show="headings", selectmode="browse")
        self.tree_aud.heading("id", text="ID")
        self.tree_aud.heading("fecha", text="Fecha / Hora (ISO)")
        self.tree_aud.heading("tipo", text="Tipo")
        self.tree_aud.heading("usuario", text="Usuario")
        self.tree_aud.heading("detalle", text="Detalle")

        self.tree_aud.column("id", width=50, anchor="center")
        self.tree_aud.column("fecha", width=155, anchor="center")
        self.tree_aud.column("tipo", width=140, anchor="center")
        self.tree_aud.column("usuario", width=175)
        self.tree_aud.column("detalle", width=330)

        self.tree_aud.tag_configure("login_fallido", background="#FEF2F2", foreground="#991B1B")
        self.tree_aud.tag_configure("eliminar", background="#FFF7ED", foreground="#9A3412")
        self.tree_aud.tag_configure("crear", background="#F0FDF4", foreground="#166534")

        scroll = ttk.Scrollbar(marco, orient="vertical", command=self.tree_aud.yview)
        self.tree_aud.configure(yscrollcommand=scroll.set)
        self.tree_aud.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")

        self.lbl_estado_aud = tk.Label(card, text="", bg=COLOR_TARJETA, fg=COLOR_TEXTO_SUAVE,
                                       font=FUENTE_PEQUENA, anchor="w")
        self.lbl_estado_aud.pack(fill="x", pady=(8, 0))

        self._cargar_eventos()

    def _cargar_eventos(self):
        try:
            exigir_administrador(self.usuario)
        except PermissionError as error:
            self._mostrar_mensaje_error(error)
            return

        conn = db_conexion.conectar()
        try:
            eventos = listar_eventos(conn, limite=20)
        finally:
            conn.close()

        for item in self.tree_aud.get_children():
            self.tree_aud.delete(item)
        for ev in eventos:
            tipo = ev["tipo"]
            if tipo == "LOGIN_FALLIDO":
                tag = ("login_fallido",)
            elif "ELIMINAR" in tipo:
                tag = ("eliminar",)
            elif "CREAR" in tipo:
                tag = ("crear",)
            else:
                tag = ()
            self.tree_aud.insert(
                "", "end", iid=str(ev["id"]), tags=tag,
                values=(ev["id"], ev["fecha_hora"], tipo, ev["usuario"] or "sin usuario", ev["detalle"]),
            )
        self.lbl_estado_aud.config(
            text=f"Mostrando {len(eventos)} evento(s)." if eventos else "No hay eventos de seguridad registrados."
        )


def main():
    configurar_dpi()
    app = ViajesAventuraApp()
    app.mainloop()


if __name__ == "__main__":
    main()
