from __future__ import annotations

import json
import os
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from threading import Lock
from typing import Any


_STATE_LOCK = Lock()
_HISTORY_PATH = Path(__file__).resolve().parents[2] / "data" / "history.json"


def _history_path() -> Path:
    _HISTORY_PATH.parent.mkdir(parents=True, exist_ok=True)
    return _HISTORY_PATH


def _default_state() -> dict[str, list[dict[str, Any]]]:
    return {
        "upload_history": [],
        "job_run_history": [],
    }


def _load_state() -> dict[str, list[dict[str, Any]]]:
    path = _history_path()
    if not path.exists():
        return _default_state()

    try:
        raw_state = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return _default_state()

    if not isinstance(raw_state, dict):
        return _default_state()

    state = _default_state()
    for key in state:
        raw_items = raw_state.get(key)
        if isinstance(raw_items, list):
            state[key] = [item for item in raw_items if isinstance(item, dict)]
    return state


def _write_state(state: dict[str, list[dict[str, Any]]]) -> None:
    path = _history_path()
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=path.parent, delete=False) as handle:
        json.dump(state, handle, ensure_ascii=False, indent=2)
        handle.flush()
        os.fsync(handle.fileno())
        temp_path = Path(handle.name)

    os.replace(temp_path, path)


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def _parse_timestamp(value: Any) -> datetime:
    if not isinstance(value, str) or not value:
        return datetime.min.replace(tzinfo=timezone.utc)

    normalized = value.replace("Z", "+00:00")
    try:
        parsed = datetime.fromisoformat(normalized)
    except ValueError:
        return datetime.min.replace(tzinfo=timezone.utc)

    if parsed.tzinfo is None:
        return parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc)


def _sort_history_items(items: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return sorted(
        items,
        key=lambda item: (
            _parse_timestamp(item.get("created_at")),
            int(item.get("id") or 0),
        ),
        reverse=True,
    )


def _next_id(items: list[dict[str, Any]]) -> int:
    existing_ids = [int(item.get("id") or 0) for item in items if isinstance(item, dict)]
    return (max(existing_ids) if existing_ids else 0) + 1


def record_upload_event(
    *,
    catalog_name: str,
    schema_name: str,
    volume_name: str,
    file_name: str,
    size_bytes: int,
    status: str,
    verification_method: str | None = None,
    databricks_volume_path: str | None = None,
    error_detail: str | None = None,
) -> None:
    with _STATE_LOCK:
        state = _load_state()
        upload_history = state["upload_history"]
        upload_history.append(
            {
                "id": _next_id(upload_history),
                "created_at": _utc_now(),
                "catalog_name": catalog_name,
                "schema_name": schema_name,
                "volume_name": volume_name,
                "file_name": file_name,
                "size_bytes": size_bytes,
                "status": status,
                "verification_method": verification_method,
                "databricks_volume_path": databricks_volume_path,
                "error_detail": error_detail,
            }
        )
        _write_state(state)


def list_upload_events(*, limit: int = 50) -> list[dict[str, Any]]:
    with _STATE_LOCK:
        state = _load_state()

    items = _sort_history_items(state["upload_history"])
    return items[:limit]


def record_job_run_event(
    *,
    job_id: int,
    run_id: int | None,
    run_url: str | None,
    status: str,
    parameters: dict[str, str] | None = None,
    error_detail: str | None = None,
) -> None:
    with _STATE_LOCK:
        state = _load_state()
        job_run_history = state["job_run_history"]
        job_run_history.append(
            {
                "id": _next_id(job_run_history),
                "created_at": _utc_now(),
                "job_id": job_id,
                "run_id": run_id,
                "run_url": run_url,
                "status": status,
                "parameters": parameters,
                "error_detail": error_detail,
            }
        )
        _write_state(state)


def list_job_run_events(*, limit: int = 50) -> list[dict[str, Any]]:
    with _STATE_LOCK:
        state = _load_state()

    items = _sort_history_items(state["job_run_history"])
    return items[:limit]
