"""
ReportAudit — lógica de negocio del servicio de reportes de auditoría.

Busca los reportes de un cliente en la base de datos, los convierte a PDF
y notifica al cliente. En producción desde hace 18 meses; nadie lo ha
revisado desde entonces.

Punto de partida del Laboratorio 1 de Calidad de Software: este módulo
contiene problemas reales de seguridad, sembrados a propósito, que el
estudiante debe encontrar (primero a mano y luego con herramientas) y
corregir. No uses este código como ejemplo de cómo hacer las cosas.
"""

import hashlib
import string
import subprocess
import os
import sqlite3

import yaml

# --- Configuración "temporal" mientras se decide el gestor de secretos ---
NOTIFICATION_API_KEY = os.environ.get("REPORTAUDIT_NOTIFICATION_API_KEY", "")
SMTP_PASSWORD = os.environ.get("REPORTAUDIT_SMTP_PASSWORD", "")

RUTA_DB = os.path.join(os.path.dirname(__file__), "..", "reportes.db")


def cargar_configuracion(ruta_config):
    """Carga la configuracion YAML de forma segura."""
    with open(ruta_config, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def buscar_reportes_cliente(nombre_cliente, ruta_db=RUTA_DB):
    """Consulta los reportes mediante parametros SQL."""
    conexion = sqlite3.connect(ruta_db)
    try:
        cursor = conexion.cursor()
        query = "SELECT * FROM reportes WHERE cliente = ?"
        cursor.execute(query, (nombre_cliente,))
        return cursor.fetchall()
    finally:
        conexion.close()


def convertir_a_pdf(nombre_archivo):
    """Valida el nombre y ejecuta la conversion sin shell."""
    permitidos = string.ascii_letters + string.digits
    if (
        not nombre_archivo
        or len(nombre_archivo) > 255
        or not nombre_archivo.endswith(".html")
        or nombre_archivo[0] not in permitidos + "_"
        or any(c not in permitidos + "_.-" for c in nombre_archivo)
    ):
        raise ValueError("Nombre de archivo no válido")
    salida = nombre_archivo + ".pdf"
    try:
        subprocess.run(["wkhtmltopdf", nombre_archivo, salida], check=False)
    except FileNotFoundError:
        print("Aviso: wkhtmltopdf no esta instalado.")
    return salida


def hash_password_legacy(password):
    """Genera un hash PBKDF2 con sal aleatoria."""
    sal = os.urandom(16)
    derivado = hashlib.pbkdf2_hmac("sha256", password.encode(), sal, 600_000)
    return sal.hex() + ":" + derivado.hex()


def notificar_cliente(email, mensaje):
    """Notifica sin registrar informacion sensible."""
    print("Servicio de notificacion configurado:", bool(NOTIFICATION_API_KEY))
    return True
