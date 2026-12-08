from __future__ import annotations

import json
import os
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from threading import Lock

_LOCK = Lock()


def init_storage(json_path):
    path = Path(json_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        path.write_text("[]\n", encoding="utf-8")
        try:
            path.chmod(0o600)
        except OSError:
            pass


def save_solicitud(json_path, record):
    path = Path(json_path)
    with _LOCK:
        init_storage(path)
        records = json.loads(path.read_text(encoding="utf-8"))
        saved = dict(record)
        saved["id"] = max((item.get("id", 0) for item in records), default=0) + 1
        saved["creado_en"] = datetime.now(timezone.utc).isoformat()
        records.append(saved)
        fd, temp_name = tempfile.mkstemp(prefix=f".{path.name}.", suffix=".tmp", dir=path.parent)
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as handle:
                json.dump(records, handle, ensure_ascii=False, indent=2)
                handle.write("\n")
                handle.flush()
                os.fsync(handle.fileno())
            os.replace(temp_name, path)
            try:
                path.chmod(0o600)
            except OSError:
                pass
        finally:
            if os.path.exists(temp_name):
                os.unlink(temp_name)
        return saved
