from __future__ import annotations

import json
import os
import uuid
from dataclasses import dataclass, asdict
from datetime import datetime, timezone


DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
AUTOMATA_STORE_PATH = os.path.join(DATA_DIR, "automata_store.json")


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _ensure_store() -> None:
    os.makedirs(DATA_DIR, exist_ok=True)
    if not os.path.exists(AUTOMATA_STORE_PATH):
        with open(AUTOMATA_STORE_PATH, "w", encoding="utf-8") as handle:
            json.dump({"automata": []}, handle, indent=2)


def _read_store() -> dict:
    _ensure_store()
    with open(AUTOMATA_STORE_PATH, "r", encoding="utf-8") as handle:
        return json.load(handle)


def _write_store(data: dict) -> None:
    _ensure_store()
    with open(AUTOMATA_STORE_PATH, "w", encoding="utf-8") as handle:
        json.dump(data, handle, indent=2, sort_keys=True)


@dataclass
class SavedAutomatonRecord:
    id: str
    name: str
    automaton: dict
    public_id: str
    created_at: str
    updated_at: str


def list_saved_automata() -> list[dict]:
    data = _read_store()
    return data.get("automata", [])


def get_saved_automaton(record_id: str) -> dict | None:
    for record in list_saved_automata():
        if record["id"] == record_id:
            return record
    return None


def get_saved_automaton_by_public_id(public_id: str) -> dict | None:
    for record in list_saved_automata():
        if record["public_id"] == public_id:
            return record
    return None


def save_automaton(name: str, automaton: dict) -> dict:
    data = _read_store()
    now = _utc_now_iso()
    record = SavedAutomatonRecord(
        id=str(uuid.uuid4()),
        name=name.strip() or "Untitled Automaton",
        automaton=automaton,
        public_id=str(uuid.uuid4()),
        created_at=now,
        updated_at=now,
    )
    data.setdefault("automata", []).append(asdict(record))
    _write_store(data)
    return asdict(record)


def delete_saved_automaton(record_id: str) -> bool:
    data = _read_store()
    records = data.get("automata", [])
    filtered = [record for record in records if record["id"] != record_id]
    if len(filtered) == len(records):
        return False
    data["automata"] = filtered
    _write_store(data)
    return True
