import os
import socket
import smtplib
import sys
from email.message import EmailMessage
import tkinter as tk
from tkinter import filedialog, messagebox
import customtkinter as ctk

# Completar dependiendo del servidor de correo, en mi caso es gmail pero si es corporativo vas a necesitar especificar el server, el puerto, contraseña y el user.
SMTP_SERVER = os.getenv("SMTP_SERVER", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SMTP_USER = os.getenv("SMTP_USER", "tucorreo@gmail.com")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD", "contraseñaDe16Caracteres")
CORREO_DESTINO_GLPI = os.getenv("GLPI_EMAIL", "destino@email.com")

LOGO_FILENAME = "logo_empresa.png"
LOGO_SUBSAMPLE = 3
CREADOR_TEXTO = "Desarrollado por Alejandro Velázquez"

RESPONSABLES = {
    "Desbloqueo de Usuario Windows": "[TI-EQUIPOS]",
    "Problemas con el Wifi": "[TI-EQUIPOS]",
    "Soporte Básico": "[TI-EQUIPOS]",
    "Sistemas: SAP, BEAS": "[TI-SAP]",
    "Desbloqueo de Usuario SAP": "[TI-SAP]",
    "Infraestructura": "[TI-INFRA]",
    "Solicitud Accesos a Carpetas": "[TI-INFRA]",
}

archivo_adjunto = None
logo_img_ref = None


def resource_path(relative_path: str) -> str:
    base_path = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base_path, relative_path)


def cargar_logo_nativo(subsample: int = 2):
    global logo_img_ref
    ruta_logo = resource_path(LOGO_FILENAME)
    if not os.path.exists(ruta_logo):
        return None
    try:
        img = tk.PhotoImage(file=ruta_logo)
        if subsample > 1:
            img = img.subsample(subsample, subsample)
        logo_img_ref = img
        return logo_img_ref
    except Exception:
        return None


def obtener_usuario_sistema() -> str:
    try:
        return os.getlogin()
    except Exception:
        return os.getenv("USERNAME") or os.getenv("USER") or "usuario_desconocido"


def obtener_ip_real() -> str:
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("8.8.8.8", 80))
            return s.getsockname()[0]
    except Exception:
        return "No detectada"


def enviar_correo_glpi(
    area: str,
    tag: str,
    asunto: str,
    detalle: str,
    usuario: str,
    equipo: str,
    ip: str,
    adjunto_path: str | None = None,
) -> None:
    if not SMTP_USER or not SMTP_PASSWORD or not CORREO_DESTINO_GLPI:
        raise ValueError("Faltan configurar los datos SMTP o el correo de destino GLPI.")

    correo_remitente = f"{usuario}@comfar.com.py"

    msg = EmailMessage()
    msg["Subject"] = f"{tag} {asunto} ({usuario})"
    msg["From"] = SMTP_USER
    msg["To"] = CORREO_DESTINO_GLPI
    msg["Reply-To"] = correo_remitente
    msg.set_content(
        f"Solicitud enviada desde la app de Soporte Comfar\n"
        f"Área / Categoría: {area} {tag}\n"
        f"{'-' * 50}\n"
        f"Detalle del usuario:\n{detalle}\n\n"
        f"{'-' * 50}\n"
        f"Datos del equipo:\n"
        f"- Usuario: {usuario}\n"
        f"- Equipo: {equipo}\n"
        f"- IP: {ip}\n"
    )

    if adjunto_path and os.path.exists(adjunto_path):
        with open(adjunto_path, "rb") as f:
            data = f.read()
        msg.add_attachment(
            data,
            maintype="application",
            subtype="octet-stream",
            filename=os.path.basename(adjunto_path),
        )

    with smtplib.SMTP(SMTP_SERVER, SMTP_PORT, timeout=10) as server:
        server.starttls()
        server.login(SMTP_USER, SMTP_PASSWORD)
        server.send_message(msg)


def seleccionar_adjunto() -> None:
    global archivo_adjunto
    ruta = filedialog.askopenfilename(
        parent=app,
        title="Seleccionar captura o archivo",
        filetypes=[
            ("Imágenes y PDF", "*.png *.jpg *.jpeg *.pdf"),
            ("Todos los archivos", "*.*"),
        ],
    )
    if ruta:
        archivo_adjunto = ruta
        lbl_adjunto.configure(
            text=f"Adjunto: {os.path.basename(ruta)}",
            text_color="#0F766E",
        )


def enviar_ticket() -> None:
    global archivo_adjunto
    seleccion = combo_area.get().strip()
    asunto = entry_asunto.get().strip()
    detalle = txt_detalle.get("1.0", tk.END).strip()

    if not seleccion or seleccion not in RESPONSABLES or not asunto or not detalle:
        messagebox.showwarning(
            "Faltan datos",
            "Completá el área/responsable, un asunto breve y el detalle del problema.",
        )
        return

    tag = RESPONSABLES[seleccion]
    usuario = obtener_usuario_sistema()
    equipo = socket.gethostname()
    ip = obtener_ip_real()

    try:
        btn_enviar.configure(state="disabled", text="Enviando...")
        app.update()

        enviar_correo_glpi(
            area=seleccion,
            tag=tag,
            asunto=asunto,
            detalle=detalle,
            usuario=usuario,
            equipo=equipo,
            ip=ip,
            adjunto_path=archivo_adjunto,
        )

        messagebox.showinfo(
            "Ticket Enviado",
            f"Tu solicitud fue enviada para {seleccion} ({tag}).\n\n"
            f"Equipo: {equipo}\nIP: {ip}",
        )
        entry_asunto.delete(0, tk.END)
        txt_detalle.delete("1.0", tk.END)
        archivo_adjunto = None
        lbl_adjunto.configure(text="Ningún archivo adjunto", text_color="#64748B")

    except Exception as exc:
        messagebox.showerror(
            "Error al enviar",
            f"No se pudo enviar el correo de soporte:\n{exc}",
        )
    finally:
        btn_enviar.configure(state="normal", text="Enviar Ticket")


# --- CONFIGURACIÓN VISUAL ---
ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

app = ctk.CTk()
app.title("SOPORTE COMFAR")
app.geometry("510x530")
app.resizable(False, False)

contenedor = ctk.CTkFrame(app, corner_radius=12)
contenedor.pack(fill="both", expand=True, padx=16, pady=16)

# Encabezado con logo nativo + título
header = ctk.CTkFrame(contenedor, fg_color="transparent")
header.pack(fill="x", padx=20, pady=(16, 10))

logo_img = cargar_logo_nativo(subsample=LOGO_SUBSAMPLE)
if logo_img:
    tk.Label(header, image=logo_img, bg="#DBDBDB").pack(side="left", padx=(0, 12))

titulos = ctk.CTkFrame(header, fg_color="transparent")
titulos.pack(side="left", fill="x", expand=True)

ctk.CTkLabel(
    titulos,
    text="Nueva Solicitud de Soporte",
    font=ctk.CTkFont(size=18, weight="bold"),
).pack(anchor="w")

ctk.CTkLabel(
    titulos,
    text="Elegí el área y completá el detalle.",
    font=ctk.CTkFont(size=12),
    text_color="#475569",
).pack(anchor="w")

# Campos del formulario
ctk.CTkLabel(
    contenedor,
    text="Incidente",
    font=ctk.CTkFont(size=12, weight="bold"),
).pack(anchor="w", padx=20)

combo_area = ctk.CTkOptionMenu(
    contenedor,
    values=list(RESPONSABLES.keys()),
    height=34,
)
combo_area.pack(fill="x", padx=20, pady=(4, 10))

ctk.CTkLabel(
    contenedor,
    text="Asunto",
    font=ctk.CTkFont(size=12, weight="bold"),
).pack(anchor="w", padx=20)

entry_asunto = ctk.CTkEntry(
    contenedor,
    placeholder_text="Ej.: No funciona la impresora, No conecta al WiFi...",
    height=34,
)
entry_asunto.pack(fill="x", padx=20, pady=(4, 10))

ctk.CTkLabel(
    contenedor,
    text="Descripción del problema",
    font=ctk.CTkFont(size=12, weight="bold"),
).pack(anchor="w", padx=20)

txt_detalle = ctk.CTkTextbox(contenedor, height=88, corner_radius=8)
txt_detalle.pack(fill="x", padx=20, pady=(4, 10))

fila_adjunto = ctk.CTkFrame(contenedor, fg_color="transparent")
fila_adjunto.pack(fill="x", padx=20, pady=(0, 12))

ctk.CTkButton(
    fila_adjunto,
    text="Adjuntar captura (Opcional)",
    width=130,
    height=30,
    fg_color="#E2E8F0",
    text_color="#0F172A",
    hover_color="#CBD5E1",
    command=seleccionar_adjunto,
).pack(side="left")

lbl_adjunto = ctk.CTkLabel(
    fila_adjunto,
    text="Ningún archivo adjunto",
    font=ctk.CTkFont(size=11),
    text_color="#64748B",
)
lbl_adjunto.pack(side="left", padx=10)

btn_enviar = ctk.CTkButton(
    contenedor,
    text="Enviar Ticket",
    height=38,
    font=ctk.CTkFont(size=13, weight="bold"),
    command=enviar_ticket,
)
btn_enviar.pack(fill="x", padx=20, pady=(0, 12))

# Pie de página
footer = ctk.CTkFrame(contenedor, fg_color="transparent")
footer.pack(fill="x", padx=20, pady=(2, 12))

ctk.CTkLabel(
    footer,
    text=CREADOR_TEXTO,
    font=ctk.CTkFont(size=8),
    text_color="#ABB5C2",
).pack(anchor="center")

app.mainloop()
