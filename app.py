from __future__ import annotations

import logging
import os
import uuid
from datetime import date
from pathlib import Path

from flask import Flask, render_template, request
from werkzeug.exceptions import RequestEntityTooLarge

from storage import init_storage, save_solicitud
from validators import MAX_FILE_SIZE, validate_ticket_submission


def create_app(test_config: dict | None = None) -> Flask:
    app = Flask(__name__)
    base_dir = Path(app.root_path)
    app.config.from_mapping(
        MAX_CONTENT_LENGTH=MAX_FILE_SIZE + 64 * 1024,
        UPLOAD_DIR=base_dir / "storage" / "uploads",
        JSON_PATH=base_dir / "storage" / "data" / "solicitudes.json",
        LOG_PATH=base_dir / "storage" / "logs" / "app.log",
    )
    if test_config:
        app.config.update(test_config)

    Path(app.config["UPLOAD_DIR"]).mkdir(parents=True, exist_ok=True)
    init_storage(app.config["JSON_PATH"])
    Path(app.config["LOG_PATH"]).parent.mkdir(parents=True, exist_ok=True)
    if not any(getattr(handler, "baseFilename", None) == str(Path(app.config["LOG_PATH"]).resolve())
               for handler in app.logger.handlers):
        file_handler = logging.FileHandler(app.config["LOG_PATH"], encoding="utf-8")
        file_handler.setLevel(logging.INFO)
        file_handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
        app.logger.addHandler(file_handler)
    app.logger.setLevel(logging.INFO)

    @app.errorhandler(RequestEntityTooLarge)
    def too_large(_error):
        return render_template("index.html", errors={"adjunto": "El archivo supera el tamaño permitido."},
                               values={}, today=date.today().isoformat()), 413

    @app.errorhandler(404)
    def not_found(_error):
        return render_template("index.html", errors={"general": "Recurso no encontrado."},
                               values={}, today=date.today().isoformat()), 404

    @app.errorhandler(405)
    def method_not_allowed(_error):
        return render_template("index.html", errors={"general": "Método no permitido."},
                               values={}, today=date.today().isoformat()), 405

    @app.route("/", methods=["GET", "POST"])
    def index():
        today = date.today().isoformat()
        if request.method == "GET":
            return render_template("index.html", errors={}, values={}, today=today), 200
        try:
            validated, errors = validate_ticket_submission(request.form, request.files.get("adjunto"), today=date.today())
            if errors:
                return render_template("index.html", errors=errors, values=request.form, today=today), 400

            ext = validated.file_extension
            filename = f"{uuid.uuid4().hex}{ext}"
            upload_path = Path(app.config["UPLOAD_DIR"]) / filename
            flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL
            fd = os.open(upload_path, flags, 0o600)
            with os.fdopen(fd, "wb") as output:
                output.write(validated.file_bytes)
            record = {
                "nombres": validated.nombres,
                "correo": validated.correo,
                "edad": validated.edad,
                "fecha_incidente": validated.fecha_incidente,
                "tipo_problema": validated.tipo_problema,
                "descripcion": validated.descripcion,
                "archivo_guardado": filename,
                "archivo_tipo": validated.file_format,
                "archivo_tamano": len(validated.file_bytes),
            }
            try:
                saved = save_solicitud(app.config["JSON_PATH"], record)
            except Exception:
                upload_path.unlink(missing_ok=True)
                raise
            app.logger.info("Solicitud %s registrada", saved["id"])
            return render_template("index.html", errors={}, values={}, today=today,
                                   success="Solicitud registrada correctamente."), 201
        except RequestEntityTooLarge:
            raise
        except Exception:
            app.logger.exception("Error al procesar solicitud")
            return render_template("index.html", errors={"general": "No se pudo procesar la solicitud. Intente nuevamente."},
                                   values=request.form, today=today), 500

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=False)
