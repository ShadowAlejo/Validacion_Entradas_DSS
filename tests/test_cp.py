import io
import json
from datetime import date, timedelta
from pathlib import Path

import pytest

import app as app_module
from app import create_app
from validators import MAX_FILE_SIZE


# Imagen JPEG real de 8 x 8 pixeles, generada sin datos personales.
VALID_JPG = (Path(__file__).parent / "fixtures" / "valid.jpg").read_bytes()


@pytest.fixture
def client(tmp_path):
    app = create_app({
        "TESTING": True,
        "UPLOAD_DIR": tmp_path / "uploads",
        "JSON_PATH": tmp_path / "data" / "solicitudes.json",
        "LOG_PATH": tmp_path / "logs" / "app.log",
    })
    return app.test_client(), app


def fields(**overrides):
    data = {
        "nombres": "Ana Pérez", "correo": "ana@example.com", "edad": "25",
        "fecha_incidente": date.today().isoformat(), "tipo_problema": "sin conexión",
        "descripcion": "La conexión se interrumpe desde esta mañana.",
        "adjunto": (io.BytesIO(VALID_JPG), "captura.jpg"),
    }
    data.update(overrides)
    return data


def send(client, data=None):
    return client.post("/", data=fields(**(data or {})), content_type="multipart/form-data")


def test_cp01_valid_submission_persisted(client):
    c, app = client
    response = send(c)
    assert response.status_code == 201
    record = json.loads((app.config["JSON_PATH"]).read_text(encoding="utf-8"))[0]
    assert record["id"] == 1
    assert (app.config["UPLOAD_DIR"] / record["archivo_guardado"]).is_file()


def test_cp02_empty_name(client):
    response = send(client[0], {"nombres": ""})
    assert response.status_code == 400
    assert "El nombre es obligatorio.".encode("utf-8") in response.data


def test_cp03_age_under_18(client):
    response = send(client[0], {"edad": "15"})
    assert response.status_code == 400
    assert "La edad debe estar entre 18 y 100 años.".encode("utf-8") in response.data


def test_cp04_invalid_email(client):
    response = send(client[0], {"correo": "usuario@"})
    assert response.status_code == 400
    assert "Ingrese un correo válido.".encode("utf-8") in response.data


def test_cp05_future_date(client):
    response = send(client[0], {"fecha_incidente": (date.today() + timedelta(days=1)).isoformat()})
    assert response.status_code == 400
    assert "La fecha del incidente no puede ser futura.".encode("utf-8") in response.data


def test_cp06_description_too_short(client):
    description = "1234567890"
    assert len(description) == 10
    response = send(client[0], {"descripcion": description})
    assert response.status_code == 400
    assert "La descripción debe tener entre 20 y 500 caracteres.".encode("utf-8") in response.data


def test_cp07_real_jpg_accepted_and_renamed(client):
    c, app = client
    assert 0 < len(VALID_JPG) < MAX_FILE_SIZE
    response = send(c)
    assert response.status_code == 201
    record = json.loads(app.config["JSON_PATH"].read_text(encoding="utf-8"))[0]
    assert record["archivo_guardado"].endswith(".jpg")
    assert record["archivo_guardado"] != "captura.jpg"
    saved_file = app.config["UPLOAD_DIR"] / record["archivo_guardado"]
    assert saved_file.read_bytes() == VALID_JPG


def test_cp08_exe_rejected(client):
    response = send(client[0], {"adjunto": (io.BytesIO(b"MZ executable"), "archivo.exe")})
    assert response.status_code == 400
    assert "Solo se aceptan JPG, PNG o PDF.".encode("utf-8") in response.data


def test_cp09_file_over_2mb_rejected(client):
    response = send(client[0], {"adjunto": (io.BytesIO(b"\xff\xd8\xff" + b"x" * (2 * 1024 * 1024)), "large.jpg")})
    assert response.status_code in (400, 413)
    assert "El archivo supera el tamaño permitido.".encode("utf-8") in response.data


def test_cp10_wrong_content_disguised_as_jpg(client):
    response = send(client[0], {"adjunto": (io.BytesIO(b"plain text"), "malware.jpg")})
    assert response.status_code == 400
    assert "Solo se aceptan JPG, PNG o PDF.".encode("utf-8") in response.data


def test_cp11_unknown_problem_type(client):
    response = send(client[0], {"tipo_problema": "otro"})
    assert response.status_code == 400
    assert "Seleccione un tipo de problema válido.".encode("utf-8") in response.data


def test_cp12_direct_post_invalid_fields_is_rejected(client):
    response = send(client[0], {
        "nombres": "", "correo": "invalido", "edad": "12",
        "fecha_incidente": "no-fecha", "tipo_problema": "otro",
        "descripcion": "breve",
    })
    assert response.status_code == 400
    for message in ("El nombre es obligatorio.", "Ingrese un correo válido.",
                    "La edad debe estar entre 18 y 100 años.", "Seleccione un tipo de problema válido."):
        assert message.encode("utf-8") in response.data


def test_client_validation_uses_spanish_without_native_report_validity(client):
    response = client[0].get("/")
    assert response.status_code == 200
    assert b"reportValidity" not in response.data
    assert "El nombre es obligatorio.".encode("utf-8") in response.data


def test_http_404_and_405_messages_in_spanish(client):
    not_found = client[0].get("/ruta-inexistente")
    assert not_found.status_code == 404
    assert "Recurso no encontrado.".encode("utf-8") in not_found.data

    not_allowed = client[0].put("/")
    assert not_allowed.status_code == 405
    assert "Método no permitido.".encode("utf-8") in not_allowed.data


@pytest.mark.parametrize("name, expected", [
    ("ab", 400), ("abc", 201), ("n" * 60, 201), ("n" * 61, 400), ("  ab  ", 400),
])
def test_name_length_boundaries(client, name, expected):
    response = send(client[0], {"nombres": name})
    assert response.status_code == expected


def test_missing_name_is_rejected(client):
    data = fields()
    data.pop("nombres")
    response = client[0].post("/", data=data, content_type="multipart/form-data")
    assert response.status_code == 400
    assert "El nombre es obligatorio.".encode("utf-8") in response.data


def max_length_valid_email():
    return "a" * 64 + "@" + "b" * 63 + "." + "c" * 63 + "." + "d" * 61


@pytest.mark.parametrize("email, expected", [
    (max_length_valid_email(), 201), ("x" * 255, 400), ("a@", 400),
    ("@b.com", 400), ("a@b", 400), ("a b@c.com", 400),
])
def test_email_boundaries_and_malformed_values(client, email, expected):
    assert len(max_length_valid_email()) == 254
    response = send(client[0], {"correo": email})
    assert response.status_code == expected


@pytest.mark.parametrize("age, expected", [
    ("18", 201), ("100", 201), ("17", 400), ("101", 400), ("25.5", 400),
    ("-1", 400), ("veinte", 400),
])
def test_age_boundaries_and_tampered_values(client, age, expected):
    assert send(client[0], {"edad": age}).status_code == expected


def test_missing_age_is_rejected(client):
    data = fields()
    data.pop("edad")
    assert client[0].post("/", data=data, content_type="multipart/form-data").status_code == 400


@pytest.mark.parametrize("incident_date", ["2025-02-30", "2025-13-01", "03/12/2025"])
def test_invalid_calendar_dates_and_format_are_rejected(client, incident_date):
    assert send(client[0], {"fecha_incidente": incident_date}).status_code == 400


@pytest.mark.parametrize("problem, expected", [
    ("sin conexión", 201), ("conexión lenta", 201), ("intermitencia", 201),
    ("Sin conexión", 400), ("sin conexion", 400), ("", 400),
])
def test_problem_type_allowlist(client, problem, expected):
    assert send(client[0], {"tipo_problema": problem}).status_code == expected


def test_missing_problem_type_is_rejected(client):
    data = fields()
    data.pop("tipo_problema")
    assert client[0].post("/", data=data, content_type="multipart/form-data").status_code == 400


@pytest.mark.parametrize("description, expected", [
    ("a" * 19, 400), ("a" * 20, 201), ("a" * 500, 201), ("a" * 501, 400),
    ("   " + "a" * 19 + "   ", 400),
])
def test_description_length_after_trim(client, description, expected):
    assert send(client[0], {"descripcion": description}).status_code == expected


@pytest.mark.parametrize("filename, content", [
    ("photo.jpeg", b"\xff\xd8\xffjpeg-data"),
    ("photo.png", b"\x89PNG\r\n\x1a\n" + b"png-data"),
    ("report.pdf", b"%PDF-1.7\n" + b"pdf-data"),
    ("photo.JPG", b"\xff\xd8\xffjpeg-data"),
    ("report.PDF", b"%PDF-1.7\n" + b"pdf-data"),
])
def test_allowed_file_signatures_and_case_insensitive_extensions(client, filename, content):
    response = send(client[0], {"adjunto": (io.BytesIO(content), filename)})
    assert response.status_code == 201


@pytest.mark.parametrize("filename, content", [
    ("empty.jpg", b""), ("bad.jpg", b"MZ executable"), ("bad.png", b"MZ executable"),
    ("bad.pdf", b"MZ executable"), ("crossed.jpg", b"\x89PNG\r\n\x1a\npng-data"),
    ("crossed.png", b"%PDF-1.7\npdf-data"), ("shell.php.jpg", b"not-an-image"),
])
def test_empty_or_disguised_files_are_rejected(client, filename, content):
    response = send(client[0], {"adjunto": (io.BytesIO(content), filename)})
    assert response.status_code == 400


def test_missing_and_empty_filename_are_rejected(client):
    data = fields()
    data.pop("adjunto")
    missing = client[0].post("/", data=data, content_type="multipart/form-data")
    assert missing.status_code == 400
    empty_name = send(client[0], {"adjunto": (io.BytesIO(b"\xff\xd8\xff"), "")})
    assert empty_name.status_code == 400


def test_exact_file_size_limit_is_accepted(client):
    image = b"\xff\xd8\xff" + b"x" * (MAX_FILE_SIZE - 3)
    response = send(client[0], {"adjunto": (io.BytesIO(image), "exact.jpg")})
    assert response.status_code == 201


def test_file_size_limit_plus_one_is_rejected(client):
    image = b"\xff\xd8\xff" + b"x" * (MAX_FILE_SIZE - 2)
    response = send(client[0], {"adjunto": (io.BytesIO(image), "too-large.jpg")})
    assert response.status_code == 400
    assert "El archivo supera el tamaño permitido.".encode("utf-8") in response.data


def test_request_limit_returns_controlled_413_without_traceback(client):
    response = send(client[0], {"adjunto": (io.BytesIO(b"x" * int(2.5 * 1024 * 1024)), "large.pdf")})
    assert response.status_code == 413
    assert "El archivo supera el tamaño permitido.".encode("utf-8") in response.data
    assert b"Traceback" not in response.data


def test_path_traversal_filename_is_stored_under_random_name(client):
    c, app = client
    response = send(c, {"adjunto": (io.BytesIO(b"\xff\xd8\xffimage"), "../../evil.jpg")})
    assert response.status_code == 201
    record = json.loads(app.config["JSON_PATH"].read_text(encoding="utf-8"))[0]
    saved = (app.config["UPLOAD_DIR"] / record["archivo_guardado"]).resolve()
    assert saved.parent == Path(app.config["UPLOAD_DIR"]).resolve()
    assert saved.name != "evil.jpg"
    assert len(saved.stem) == 32


def test_uploaded_files_are_not_publicly_served(client):
    response = send(client[0])
    assert response.status_code == 201
    record = json.loads(client[1].config["JSON_PATH"].read_text(encoding="utf-8"))[0]
    public_response = client[0].get("/storage/uploads/" + record["archivo_guardado"])
    assert public_response.status_code == 404


def test_invalid_request_creates_no_orphan_file_or_record(client):
    c, app = client
    response = send(c, {"edad": "15"})
    assert response.status_code == 400
    assert list(Path(app.config["UPLOAD_DIR"]).iterdir()) == []
    assert json.loads(Path(app.config["JSON_PATH"]).read_text(encoding="utf-8")) == []


def test_storage_failure_is_logged_and_does_not_leak_or_leave_upload(client, monkeypatch):
    c, app = client
    secret_details = r"C:\internal\private-path; SELECT * FROM private_table"

    def fail_save(_path, _record):
        raise RuntimeError(secret_details)

    monkeypatch.setattr(app_module, "save_solicitud", fail_save)
    response = send(c)
    assert response.status_code == 500
    assert "No se pudo procesar la solicitud. Intente nuevamente.".encode("utf-8") in response.data
    assert b"Traceback" not in response.data
    assert secret_details.encode("utf-8") not in response.data
    assert b"private_table" not in response.data
    log = Path(app.config["LOG_PATH"]).read_text(encoding="utf-8")
    assert "RuntimeError" in log and secret_details in log
    assert list(Path(app.config["UPLOAD_DIR"]).iterdir()) == []
    assert json.loads(Path(app.config["JSON_PATH"]).read_text(encoding="utf-8")) == []


def test_invalid_values_are_html_escaped_when_returned(client):
    payload = "<script>alert(1)</script>"
    response = send(client[0], {"nombres": payload, "correo": "invalid"})
    assert response.status_code == 400
    assert payload.encode("utf-8") not in response.data
    assert b"&lt;script&gt;alert(1)&lt;/script&gt;" in response.data
