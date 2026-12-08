from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date
from pathlib import PurePath

MAX_FILE_SIZE = 2 * 1024 * 1024
ALLOWED_TYPES = {".jpg": ("JPG", b"\xff\xd8\xff"), ".jpeg": ("JPG", b"\xff\xd8\xff"),
                 ".png": ("PNG", b"\x89PNG\r\n\x1a\n"), ".pdf": ("PDF", b"%PDF-")}
EMAIL_REGEX = re.compile(r"^[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+@[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?(?:\.[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?)+$")
PROBLEM_TYPES = ("sin conexión", "conexión lenta", "intermitencia")


@dataclass(frozen=True)
class ValidatedTicket:
    nombres: str
    correo: str
    edad: int
    fecha_incidente: str
    tipo_problema: str
    descripcion: str
    file_bytes: bytes
    file_extension: str
    file_format: str


def validate_ticket_submission(form, file_storage, today=None):
    today = today or date.today()
    errors = {}
    nombres = (form.get("nombres") or "").strip()
    correo = (form.get("correo") or "").strip()
    edad_raw = (form.get("edad") or "").strip()
    fecha = (form.get("fecha_incidente") or "").strip()
    tipo = (form.get("tipo_problema") or "").strip()
    descripcion = (form.get("descripcion") or "").strip()

    if not nombres:
        errors["nombres"] = "El nombre es obligatorio."
    elif not 3 <= len(nombres) <= 60:
        errors["nombres"] = "El nombre debe tener entre 3 y 60 caracteres."
    if len(correo) > 254 or not EMAIL_REGEX.fullmatch(correo):
        errors["correo"] = "Ingrese un correo válido."
    try:
        edad = int(edad_raw)
        if not 18 <= edad <= 100:
            raise ValueError
    except (ValueError, TypeError):
        edad = 0
        errors["edad"] = "La edad debe estar entre 18 y 100 años."
    try:
        parsed_date = date.fromisoformat(fecha)
        if parsed_date.isoformat() != fecha:
            raise ValueError
    except ValueError:
        errors["fecha_incidente"] = "Ingrese una fecha válida y no futura."
    else:
        if parsed_date > today:
            errors["fecha_incidente"] = "La fecha del incidente no puede ser futura."
    if tipo not in PROBLEM_TYPES:
        errors["tipo_problema"] = "Seleccione un tipo de problema válido."
    if not 20 <= len(descripcion) <= 500:
        errors["descripcion"] = "La descripción debe tener entre 20 y 500 caracteres."

    file_bytes = b""
    file_extension = ""
    file_format = ""
    if file_storage is None or not getattr(file_storage, "filename", ""):
        errors["adjunto"] = "Adjunte un archivo válido."
    else:
        file_extension = PurePath(file_storage.filename).suffix.lower()
        if file_extension not in ALLOWED_TYPES:
            errors["adjunto"] = "Solo se aceptan JPG, PNG o PDF."
        else:
            file_bytes = file_storage.read(MAX_FILE_SIZE + 1)
            if not file_bytes:
                errors["adjunto"] = "Adjunte un archivo válido."
            elif len(file_bytes) > MAX_FILE_SIZE:
                errors["adjunto"] = "El archivo supera el tamaño permitido."
            else:
                file_format, signature = ALLOWED_TYPES[file_extension]
                if not file_bytes.startswith(signature):
                    errors["adjunto"] = "Solo se aceptan JPG, PNG o PDF."

    if errors:
        return None, errors
    return ValidatedTicket(nombres, correo, edad, fecha, tipo, descripcion,
                           file_bytes, file_extension, file_format), {}
