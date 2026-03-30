"""YAML/JSON rule compiler scaffolding."""

from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from .scaffold_common import PACK_ROOT, canonicalize, sha256_hex
from .scaffold_schemas import validate_canonical_rule

COMPILER_VERSION = "seed-pack-v0.1.0"


def _load_rule_document(path: Path) -> dict[str, Any]:
    if path.suffix.lower() == ".json":
        return json.loads(path.read_text(encoding="utf-8"))

    try:
        import yaml
    except Exception as exc:  # pragma: no cover - dependency guard
        raise RuntimeError("Missing dependency 'pyyaml'. Install it before compiling YAML rules.") from exc

    return yaml.safe_load(path.read_text(encoding="utf-8"))


def _build_canonical(rule_doc: dict[str, Any], authoring_format: str, compiled_at: str) -> dict[str, Any]:
    effective = dict(rule_doc.get("effective", {}))
    effective.setdefault("effective_end", None)
    effective.setdefault("timezone", "America/Los_Angeles")

    outputs = dict(rule_doc.get("outputs", {}))
    outputs.setdefault("line_items", [])
    outputs.setdefault("proposal_notes", [])
    outputs.setdefault("derived_fields", [])
    outputs.setdefault("flags", [])

    canonical = {
        "schema_version": str(rule_doc.get("schema_version", "1.0.0")),
        "rule_id": str(rule_doc.get("rule_id", rule_doc["rule_code"])),
        "rule_code": str(rule_doc["rule_code"]),
        "rule_name": str(rule_doc["rule_name"]),
        "version": str(rule_doc["version"]),
        "status": str(rule_doc["status"]),
        "engine": {
            "authoring_format": authoring_format,
            "canonical_format": "json",
            "execution_ir": "jsonlogic",
        },
        "jurisdiction_scope": rule_doc["jurisdiction_scope"],
        "effective": effective,
        "sources": list(rule_doc.get("sources", [])),
        "inputs": list(rule_doc.get("inputs", [])),
        "applicable_if": rule_doc.get("applicable_if", {"always": True}),
        "outputs": outputs,
        "blockers": list(rule_doc.get("blockers", [])),
    }

    canonical = canonicalize(canonical)
    canonical_sha256 = sha256_hex(canonical)

    compiled_payload = {
        "applicable_if": canonical["applicable_if"],
        "outputs": canonical["outputs"],
        "blockers": canonical["blockers"],
    }
    compile_hash = sha256_hex(compiled_payload)

    canonical["compiled"] = {
        "compiler_version": COMPILER_VERSION,
        "compile_hash": compile_hash,
        "compiled_at": compiled_at,
        "jsonlogic": compiled_payload,
        "canonical_sha256": canonical_sha256,
    }
    return canonicalize(canonical)


def compile_rule_file(path: str | Path) -> dict[str, Any]:
    rule_path = Path(path).resolve()
    if PACK_ROOT not in rule_path.parents and rule_path != PACK_ROOT:
        raise ValueError("Rule path must be inside the fixture pack.")

    compiled_at = datetime.now(UTC).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    rule_doc = _load_rule_document(rule_path)
    authoring_format = "yaml" if rule_path.suffix.lower() in {".yaml", ".yml"} else "json"
    canonical = _build_canonical(rule_doc=rule_doc, authoring_format=authoring_format, compiled_at=compiled_at)
    validate_canonical_rule(canonical)
    return canonical

