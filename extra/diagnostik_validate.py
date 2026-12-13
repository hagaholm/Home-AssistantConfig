"""Validering av datagrunden för diagnostiken (PLAN_PROBLEMREGISTER fas 2.7).

Läser bara HA:s entitets-, enhets- och etikettregister i .storage plus YAML/Jinja
i repot. Inga andra filer i .storage öppnas.

Kontroller:
  FEL     etikett som används i en mall (label_entities('x') m.fl.) finns inte i HA
  FEL     någon av diagnostikens etiketter saknas
  VARNING lampa (ej grupp) utan rum, varken på entiteten eller enheten
  VARNING läckagegivare (moisture) utan etiketten kritisk
  INFO    diagnostiketikett som inte sitter på något

Etiketten diagnostik_ignorera undantar en entitet från alla kontroller.

Körs:  py extra/diagnostik_validate.py [--strict]
Avslutas med 1 vid FEL, och med --strict även vid VARNING. Saknas .storage
hoppas valideringen över (exit 0).
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
STORAGE = REPO / ".storage"
REGISTRY_FILES = {
    "entities": "core.entity_registry",
    "devices": "core.device_registry",
    "labels": "core.label_registry",
}
DIAG_LABELS = {"kritisk", "diagnostik_ignorera", "medvetet_av", "sasong"}
LABEL_CALL = re.compile(r"label_(?:entities|devices|areas)\(\s*['\"]([^'\"]+)['\"]\s*\)")
# Filer som enligt AGENTS.md kan innehålla hemligheter öppnas aldrig.
SENSITIVE = ("secret", "token", "password", "credential", ".env")
SCAN_DIRS = ("packages", "custom_templates", "automations", "scripts", "dashboards")
SKIP_DIRS = {".storage", ".git", "deps", "tts", "www", "node_modules", "custom_components", "backups"}


def load_registry(name: str) -> dict:
    with open(STORAGE / REGISTRY_FILES[name], encoding="utf-8") as f:
        return json.load(f)["data"]


def labels_used_in_templates() -> dict[str, list[str]]:
    used: dict[str, list[str]] = {}
    candidates = list(REPO.glob("*.yaml"))
    for folder in SCAN_DIRS:
        candidates += list((REPO / folder).rglob("*.yaml")) + list((REPO / folder).rglob("*.jinja"))
    for path in candidates:
        if not path.is_file():
            continue
        rel = path.relative_to(REPO)
        if rel.parts[0] in SKIP_DIRS or any(s in p.lower() for p in rel.parts for s in SENSITIVE):
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        for m in LABEL_CALL.finditer(text):
            used.setdefault(m.group(1), []).append(str(rel))
    return used


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--strict", action="store_true", help="avsluta med 1 även vid varningar")
    args = parser.parse_args()

    if not all((STORAGE / f).is_file() for f in REGISTRY_FILES.values()):
        print("diagnostik_validate: .storage saknas, hoppar över")
        return 0

    entities = load_registry("entities")["entities"]
    devices = {d["id"]: d for d in load_registry("devices")["devices"]}
    label_ids = {l["label_id"] for l in load_registry("labels")["labels"]}

    errors: list[str] = []
    warnings: list[str] = []
    infos: list[str] = []

    for label in sorted(DIAG_LABELS - label_ids):
        errors.append(f"Etiketten '{label}' saknas i HA")

    for label, files in sorted(labels_used_in_templates().items()):
        if label not in label_ids:
            errors.append(f"Etiketten '{label}' används i {', '.join(sorted(set(files)))} men finns inte i HA")

    in_use: set[str] = set()
    for e in entities:
        labels = set(e.get("labels") or [])
        in_use |= labels
        if e.get("disabled_by") or "diagnostik_ignorera" in labels:
            continue
        eid = e["entity_id"]
        domain = eid.split(".", 1)[0]
        device = devices.get(e.get("device_id") or "")
        area = e.get("area_id") or (device or {}).get("area_id")

        if domain == "light" and e.get("platform") != "group" and not area:
            warnings.append(f"Lampa utan rum: {eid}")

        device_class = e.get("device_class") or e.get("original_device_class")
        if domain == "binary_sensor" and device_class == "moisture" and "kritisk" not in labels:
            warnings.append(f"Läckagegivare utan etiketten kritisk: {eid}")

    for d in devices.values():
        in_use |= set(d.get("labels") or [])
    for label in sorted(DIAG_LABELS & label_ids - in_use):
        infos.append(f"Etiketten '{label}' sitter inte på något")

    for prefix, items in (("FEL", errors), ("VARNING", warnings), ("INFO", infos)):
        for item in items:
            print(f"{prefix}: {item}")
    print(f"diagnostik_validate: {len(errors)} fel, {len(warnings)} varningar, {len(infos)} info")

    if errors or (args.strict and warnings):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
