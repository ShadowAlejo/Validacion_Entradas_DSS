# Sistema de Registro de Solicitudes de Soporte Técnico

Repositorio en GitHub: https://github.com/ShadowAlejo/Validacion_Entradas_DSS

Aplicación web desarrollada en **Python y Flask** (Desarrollo de Software Seguro — Laboratorio 1) que permite registrar tickets de soporte técnico de servicios de conectividad aplicando prácticas de **validación en doble capa (cliente y servidor)**, **almacenamiento seguro de archivos** y **manejo defensivo de errores**.

---

## ¿Qué es y qué hace el proyecto?

El sistema expone un formulario web en el que un usuario reporta un incidente técnico ingresando:
- **Nombres** (3 a 60 caracteres).
- **Correo electrónico** (formato RFC válido, máximo 254 caracteres).
- **Edad** (entero entre 18 y 100 años).
- **Fecha del incidente** (formato ISO `YYYY-MM-DD`, no futura).
- **Tipo de problema** (`sin conexión`, `conexión lenta` o `intermitencia`).
- **Descripción** (20 a 500 caracteres).
- **Archivo adjunto de evidencia** (`JPG`, `PNG` o `PDF`, máximo 2 MB).

### Características de seguridad implementadas
- **Doble validación**: Validación preventiva en navegador (HTML5 + JavaScript Vanilla) y validación estricta en el servidor (`validators.py`).
- **Inspección real de archivos**: Verificación de extensión, límite de peso (`MAX_CONTENT_LENGTH` y lectura acotada) y validación de firmas binarias (*magic bytes*) para impedir archivos ejecutables o maliciosos renombrados.
- **Almacenamiento seguro**:
  - Los adjuntos se renombran con identificadores aleatorios (`UUIDv4`) descartando el nombre original para evitar *Path Traversal* y colisiones (`storage/uploads/`).
  - Las solicitudes se guardan en `storage/data/solicitudes.json` mediante **escritura atómica** (`tempfile` + `os.fsync` + `os.replace`) y bloqueo de concurrencia (`threading.Lock`).
- **Manejo defensivo de errores**: Controladores personalizados para códigos HTTP `400`, `404`, `405`, `413` y `500`, modo `debug=False`, *rollback* de archivos si falla la persistencia y bitácora interna en `storage/logs/app.log` sin exponer trazas al usuario.

---

## Estructura del Proyecto

```text
Laboratorio 1/
├── app.py                            # Punto de entrada y configuración de Flask
├── validators.py                     # Reglas de validación de campos y magic bytes
├── storage.py                        # Persistencia atómica en JSON con bloqueo de hilos
├── requirements.txt                  # Dependencias del proyecto (Flask, pytest)
├── templates/
│   └── index.html                    # Vista HTML5 + validación preventiva en JavaScript
├── static/
│   └── styles.css                    # Estilos CSS responsivos
├── storage/                          # Generado automáticamente al iniciar la app
│   ├── data/solicitudes.json         # Registros de solicitudes
│   ├── uploads/                      # Archivos adjuntos renombrados con UUID
│   └── logs/app.log                  # Registro interno de eventos y errores
├── tests/
│   ├── test_cp.py                    # Suite de casos de prueba automatizados (Pytest)
│   └── fixtures/valid.jpg            # Imagen de prueba sin datos personales
└── INFORME_RESULTADOS_PRUEBAS.md     # Informe detallado de ejecución de pruebas
```

---

## Requisitos Previos

- **Python 3.10 o superior** (probado con Python 3.12).
- `pip` y módulo `venv` incluidos en la instalación de Python.

---

## Instalación y Ejecución

Abre una terminal en la carpeta raíz del proyecto (`Laboratorio 1`) y sigue estos pasos:

### 1. Crear y activar el entorno virtual

**En Windows (PowerShell):**
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**En Windows (CMD):**
```cmd
python -m venv .venv
.venv\Scripts\activate.bat
```

**En Linux / macOS:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 2. Instalar las dependencias

```powershell
pip install -r requirements.txt
```

### 3. Ejecutar la aplicación

```powershell
python app.py
```

Una vez iniciado el servidor, abre en el navegador:
- **URL local:** `http://127.0.0.1:5000`

*(Para detener el servidor, presiona `Ctrl + C` en la terminal).*

---

## Ejecución de Pruebas Automatizadas

El proyecto cuenta con pruebas funcionales y de seguridad en `tests/test_cp.py`. Para ejecutarlas con el entorno virtual activo:

```powershell
pytest -v
```
