# Informe de resultados de pruebas

**Proyecto:** Nueva solicitud de soporte  
**Archivo evaluado:** [tests/test_cp.py](tests/test_cp.py)  
**Fecha de elaboración:** 5 de diciembre de 2026  
**Fuente de resultados:** salida de pytest proporcionada por el usuario.

## 1. Resumen de resultados

La salida proporcionada registra **70 pruebas aprobadas (PASSED)**: los 12 casos obligatorios y 58 casos adicionales, incluidos los generados mediante parametrización. No aparecen pruebas fallidas ni omitidas en el listado recibido.

| Indicador | Resultado |
|---|---:|
| Casos registrados en la salida | 70 |
| Casos aprobados | 70 |
| Casos fallidos en el listado | 0 |
| Casos omitidos en el listado | 0 |
| Porcentaje de aprobación | 100 % |
| Casos obligatorios aprobados | 12 de 12 |
| Casos adicionales aprobados | 58 de 58 |

El porcentaje corresponde a los casos ejecutados, no a cobertura de líneas de código ni a una garantía de ausencia de defectos. La salida compartida no incluye duración, versiones del entorno ni fecha exacta de ejecución; esos datos no se infieren. Este informe documenta la ejecución reportada por el usuario, no una nueva ejecución realizada por el asistente.

## 2. Objetivo y metodología

El objetivo fue verificar la aceptación de solicitudes válidas, el rechazo de entradas inválidas, los controles básicos de archivos y el manejo defensivo de errores.

Las pruebas emplean pytest y el cliente de pruebas de Flask. Las solicitudes se envían directamente a la aplicación mediante POST y `multipart/form-data`, sin necesitar un navegador ni un servidor HTTP externo. Cada instancia de la fixture configura directorios temporales para adjuntos, registros JSON y logs mediante `tmp_path`.

Los datos de prueba son ficticios: nombre de ejemplo, correo `ana@example.com`, edad de 25 años y descripción de un incidente simulado. La imagen [tests/fixtures/valid.jpg](tests/fixtures/valid.jpg) es un JPG real generado de 8 × 8 píxeles y 647 bytes, sin datos personales. Otros casos utilizan contenidos sintéticos para probar firmas, tamaños y rechazos; los bytes usados como supuesto ejecutable no constituyen un programa ejecutable real.

Un estado `PASSED` significa que se cumplieron todas las aserciones del caso. Los resultados obtenidos de las tablas se interpretan a partir de esas aserciones y del estado reportado; la salida no contiene un volcado de cada respuesta HTTP.

## 3. Resultados de los 12 casos obligatorios

| ID | Acción y datos utilizados | Resultado esperado | Resultado obtenido según las aserciones aprobadas | Estado |
|---|---|---|---|---|
| CP-01 | Enviar todos los campos válidos y un JPG real. | Solicitud aceptada. | HTTP 201; registro con ID 1 y archivo almacenado existente. | PASSED — Cumple |
| CP-02 | Enviar `nombres=""`. | Solicitud rechazada. | HTTP 400 y mensaje «El nombre es obligatorio.». | PASSED — Cumple |
| CP-03 | Enviar edad `15`. | Solicitud rechazada. | HTTP 400 y mensaje de edad entre 18 y 100 años. | PASSED — Cumple |
| CP-04 | Enviar correo `usuario@`. | Solicitud rechazada. | HTTP 400 y mensaje «Ingrese un correo válido.». | PASSED — Cumple |
| CP-05 | Enviar la fecha actual más un día. | Solicitud rechazada. | HTTP 400 y mensaje de fecha futura no permitida. | PASSED — Cumple |
| CP-06 | Enviar `1234567890`, exactamente 10 caracteres. | Solicitud rechazada. | HTTP 400 y mensaje de descripción entre 20 y 500 caracteres. | PASSED — Cumple |
| CP-07 | Adjuntar el JPG real de 647 bytes. | Archivo aceptado. | HTTP 201; nombre distinto del original, extensión `.jpg` y contenido almacenado idéntico al enviado. | PASSED — Cumple |
| CP-08 | Adjuntar `archivo.exe` con contenido sintético `MZ executable`. | Archivo rechazado. | HTTP 400 y mensaje de formatos permitidos. | PASSED — Cumple |
| CP-09 | Adjuntar `large.jpg` con 2 097 155 bytes, superior al límite de 2 097 152 bytes. | Archivo rechazado. | Respuesta de rechazo dentro de los códigos admitidos por el test (400 o 413) y mensaje de tamaño excesivo. La salida no identifica cuál de los dos se recibió. | PASSED — Cumple |
| CP-10 | Enviar el contenido de texto `plain text` bajo el nombre `malware.jpg`. | Rechazo por contenido incompatible. | HTTP 400 y mensaje de formatos permitidos, pese a la extensión `.jpg`. | PASSED — Cumple |
| CP-11 | Enviar tipo de problema `otro`. | Solicitud rechazada. | HTTP 400 y mensaje de tipo de problema inválido. | PASSED — Cumple |
| CP-12 | Enviar un POST directo con nombre vacío, correo inválido, edad 12, fecha inválida, tipo `otro` y descripción breve. | Rechazo desde el servidor sin controles del navegador. | HTTP 400; se verifican los mensajes de nombre, correo, edad y tipo de problema. | PASSED — Cumple |

### Evidencia textual de los casos obligatorios

Extracto de la salida proporcionada, con espacios de alineación y porcentajes de avance omitidos:

```text
tests/test_cp.py::test_cp01_valid_submission_persisted PASSED
tests/test_cp.py::test_cp02_empty_name PASSED
tests/test_cp.py::test_cp03_age_under_18 PASSED
tests/test_cp.py::test_cp04_invalid_email PASSED
tests/test_cp.py::test_cp05_future_date PASSED
tests/test_cp.py::test_cp06_description_too_short PASSED
tests/test_cp.py::test_cp07_real_jpg_accepted_and_renamed PASSED
tests/test_cp.py::test_cp08_exe_rejected PASSED
tests/test_cp.py::test_cp09_file_over_2mb_rejected PASSED
tests/test_cp.py::test_cp10_wrong_content_disguised_as_jpg PASSED
tests/test_cp.py::test_cp11_unknown_problem_type PASSED
tests/test_cp.py::test_cp12_direct_post_invalid_fields_is_rejected PASSED
```

## 4. Resultados adicionales

Cada fila agrupa las instancias de una función de prueba. En todas ellas, el resultado obtenido coincide con las aserciones descritas y todas las instancias aparecen como `PASSED` en la salida recibida.

| Función de prueba | Casos | Resultado esperado y obtenido | Estado |
|---|---:|---|---|
| `test_client_validation_uses_spanish_without_native_report_validity` | 1 | GET devuelve 200; el HTML contiene el mensaje en español y no contiene `reportValidity`. | PASSED |
| `test_http_404_and_405_messages_in_spanish` | 1 | Ruta inexistente devuelve 404 y PUT no permitido devuelve 405, ambos con mensajes en español. | PASSED |
| `test_name_length_boundaries` | 5 | Acepta nombres de 3 y 60 caracteres; rechaza 2, 61 y 2 rodeados de espacios. | 5 PASSED |
| `test_missing_name_is_rejected` | 1 | Omisión del campo nombre produce 400 y mensaje obligatorio. | PASSED |
| `test_email_boundaries_and_malformed_values` | 6 | Acepta el correo válido de 254 caracteres; rechaza 255 caracteres, `a@`, `@b.com`, `a@b` y `a b@c.com`. | 6 PASSED |
| `test_age_boundaries_and_tampered_values` | 7 | Acepta 18 y 100; rechaza 17, 101, 25.5, -1 y `veinte`. | 7 PASSED |
| `test_missing_age_is_rejected` | 1 | Edad ausente produce 400. | PASSED |
| `test_invalid_calendar_dates_and_format_are_rejected` | 3 | Rechaza `2025-02-30`, `2025-13-01` y `03/12/2025`. | 3 PASSED |
| `test_problem_type_allowlist` | 6 | Acepta los tres valores permitidos; rechaza `Sin conexión`, `sin conexion` y cadena vacía. | 6 PASSED |
| `test_missing_problem_type_is_rejected` | 1 | Tipo de problema ausente produce 400. | PASSED |
| `test_description_length_after_trim` | 5 | Acepta 20 y 500 caracteres; rechaza 19, 501 y 19 rodeados de espacios. | 5 PASSED |
| `test_allowed_file_signatures_and_case_insensitive_extensions` | 5 | Acepta firmas sintéticas asociadas a `.jpeg`, `.png`, `.pdf`, `.JPG` y `.PDF`. | 5 PASSED |
| `test_empty_or_disguised_files_are_rejected` | 7 | Rechaza archivo vacío; contenido MZ con extensión JPG, PNG o PDF; firmas cruzadas; y contenido inválido en `shell.php.jpg`. | 7 PASSED |
| `test_missing_and_empty_filename_are_rejected` | 1 | Rechaza tanto adjunto ausente como nombre de archivo vacío. | PASSED |
| `test_exact_file_size_limit_is_accepted` | 1 | Acepta contenido sintético con firma JPG de exactamente 2 097 152 bytes. | PASSED |
| `test_file_size_limit_plus_one_is_rejected` | 1 | Rechaza 2 097 153 bytes con HTTP 400 y mensaje de tamaño. | PASSED |
| `test_request_limit_returns_controlled_413_without_traceback` | 1 | Petición con archivo de aproximadamente 2.5 MiB produce 413 y no muestra `Traceback`. | PASSED |
| `test_path_traversal_filename_is_stored_under_random_name` | 1 | `../../evil.jpg` se guarda dentro del directorio configurado, con nombre diferente y base de 32 caracteres. | PASSED |
| `test_uploaded_files_are_not_publicly_served` | 1 | Intento de acceder al adjunto por `/storage/uploads/` devuelve 404. | PASSED |
| `test_invalid_request_creates_no_orphan_file_or_record` | 1 | Solicitud inválida produce 400 sin archivos ni registros residuales. | PASSED |
| `test_storage_failure_is_logged_and_does_not_leak_or_leave_upload` | 1 | Fallo simulado de almacenamiento devuelve 500 genérico, registra detalles internamente, no filtra información técnica y elimina el adjunto. | PASSED |
| `test_invalid_values_are_html_escaped_when_returned` | 1 | Entrada con etiqueta `script` se devuelve escapada en una respuesta 400. | PASSED |
| **Total adicional** | **58** | **Todas las aserciones aprobadas según la salida recibida.** | **58 PASSED** |

## 5. Incidencias y ajustes de las pruebas

No se reportan pruebas fallidas en la ejecución suministrada. Por tanto, no corresponde inventar causas ni correcciones de fallos para esta corrida.

Antes de esta salida se ajustaron los datos de prueba para alinearlos con los requisitos:

| Observación previa | Ajuste realizado | Resultado reportado posteriormente |
|---|---|---|
| El adjunto predeterminado solo simulaba la firma JPEG. | Se incorporó `tests/fixtures/valid.jpg`, un JPG real utilizado en CP-01 y CP-07. | Ambos casos PASSED. |
| CP-02 enviaba espacios en vez de una cadena vacía. | Se cambió a `nombres=""`. | CP-02 PASSED. |
| CP-04 usaba otro ejemplo de correo inválido. | Se cambió a `usuario@`. | CP-04 PASSED. |
| CP-06 usaba una descripción de 9 caracteres. | Se cambió a `1234567890` y se comprobó su longitud. | CP-06 PASSED. |
| CP-07 no comprobaba la conservación del contenido. | Se agregó comparación entre bytes enviados y almacenados, además del límite de tamaño. | CP-07 PASSED. |

Estos ajustes corrigen la adecuación de los casos a la consigna; no representan fallos de aplicación observados en la ejecución reportada.

## 6. Alcance y limitaciones

- La evidencia es textual: estados de pytest aportados por el usuario. No se adjuntaron capturas del navegador ni de la terminal.
- Las pruebas usan el cliente de Flask. La prueba de mensajes del cliente inspecciona HTML; no ejecuta JavaScript ni demuestra interacciones reales del navegador.
- CP-07 utiliza un JPG real. Varias pruebas adicionales de formatos usan solamente firmas y contenido sintético, por lo que no demuestran validación completa de la estructura de imágenes o PDF.
- La prueba de acceso público verifica una ruta de Flask; no acredita los permisos del sistema de archivos ni la configuración de un servidor de producción.
- El caso de fallo de almacenamiento acredita el tratamiento de esa excepción simulada, sin demostrar cobertura de todos los errores posibles.
- El límite denominado «2 MB» en el proyecto equivale a `2 * 1024 * 1024` bytes (2 MiB).

## 7. Conclusiones

1. Los 12 casos obligatorios aparecen aprobados. Las aserciones verifican aceptación y persistencia de datos válidos, así como rechazo de las entradas inválidas contempladas en la consigna.
2. Las pruebas de límites y campos manipulados confirman, para los valores ensayados, que el servidor aplica reglas de edad, longitud, fecha y lista permitida sin depender del navegador.
3. Los casos de archivos demuestran aceptación de un JPG real, rechazo de tamaños excesivos y firmas incompatibles, y almacenamiento bajo un nombre distinto del suministrado. No acreditan una inspección estructural completa de todos los formatos.
4. El fallo de almacenamiento simulado muestra una respuesta defensiva: mensaje genérico al usuario, registro técnico interno y limpieza del archivo para evitar residuos.

## 8. Recomendaciones

1. Conservar la salida completa y un reporte JUnit en futuras ejecuciones para registrar duración, resultados y trazabilidad sin depender de copiar la terminal.
2. Agregar pruebas en navegador para verificar que JavaScript impide envíos inválidos y que los mensajes se muestran y actualizan correctamente.
3. Ampliar la validación de archivos y sus pruebas con imágenes y PDF reales, archivos truncados y contenido inválido que conserve una firma correcta, porque la firma inicial por sí sola no verifica toda la estructura.
4. Verificar permisos y ausencia de ejecución en el entorno de despliegue, ya que las pruebas de rutas HTTP no sustituyen esos controles.

## 9. Reproducción y conservación de evidencia

Desde la raíz del proyecto, con un entorno virtual funcional y las dependencias instaladas:

```powershell
# Ejecutar la suite y conservar evidencia textual y estructurada.
.\.venv\Scripts\python.exe -m pytest tests/test_cp.py -v --junitxml=resultados_pruebas.xml 2>&1 | Tee-Object -FilePath resultados_pruebas.txt

# Ejecutar únicamente los 12 casos obligatorios.
.\.venv\Scripts\python.exe -m pytest tests/test_cp.py -v -k "test_cp"
```

Los archivos `resultados_pruebas.xml` y `resultados_pruebas.txt` se generarán al ejecutar el primer comando; no se presentan como evidencias ya creadas en este informe.
