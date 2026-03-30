"""JSON Schema loading/validation helpers."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .scaffold_common import SCHEMAS_DIR


def _load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _require_jsonschema() -> tuple[Any, Any]:
    try:
        import jsonschema
        from jsonschema import FormatChecker
    except Exception as exc:  # pragma: no cover - dependency guard
        raise RuntimeError(
            "Missing dependency 'jsonschema'. Install it before running validation scaffolding."
        ) from exc
    return jsonschema, FormatChecker


def validate_canonical_rule(payload: dict[str, Any]) -> None:
    jsonschema, FormatChecker = _require_jsonschema()
    schema = _load_json(SCHEMAS_DIR / "canonical_rule.schema.json")
    jsonschema.validate(instance=payload, schema=schema, format_checker=FormatChecker())


def validate_rule_evaluation(payload: dict[str, Any]) -> None:
    jsonschema, FormatChecker = _require_jsonschema()
    schema = _load_json(SCHEMAS_DIR / "rule_evaluation.schema.json")
    jsonschema.validate(instance=payload, schema=schema, format_checker=FormatChecker())

