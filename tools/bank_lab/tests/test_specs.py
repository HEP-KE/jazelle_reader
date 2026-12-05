"""Tests of the field specs in ``specs/``: their layout and the documentation of each field."""

from collections import Counter
from pathlib import Path

import pytest
import yaml
from bank_lab.blocks import BLOCK_SIZES
from bank_lab.config import FIELD_LABELS, RECORD_KINDS
from bank_lab.verify import coverage, type_width

SPEC_DIR = Path(__file__).resolve().parents[1] / "specs"
SPEC_PATHS = sorted(SPEC_DIR.glob("*.yaml"))


def test_specs_exist():
    assert SPEC_PATHS, f"no specs in {SPEC_DIR}"


@pytest.fixture(params=SPEC_PATHS, ids=lambda path: path.stem)
def spec(request):
    """One spec, parsed."""
    return yaml.safe_load(request.param.read_text())


def test_spec_fills_its_block(spec):
    size = BLOCK_SIZES[spec["block"]]
    fields = spec["fields"]
    outside = [field["name"] for field in fields
               if field["offset"] < 0 or field["offset"] + type_width(field["type"]) > size]
    uncovered, overlaps = coverage(fields, size)
    assert outside == [], "fields outside the block"
    assert uncovered == [], "byte ranges no field covers"
    assert overlaps == [], "byte ranges more than one field covers"


def test_spec_documents_its_fields(spec):
    assert set(spec.get("kinds", RECORD_KINDS)) <= set(RECORD_KINDS)
    repeated = [name for name, n in Counter(field["name"] for field in spec["fields"]).items() if n > 1]
    assert repeated == [], "field names used twice"
    for field in spec["fields"]:
        assert field.get("label") in FIELD_LABELS, field["name"]
        assert str(field.get("meaning", "")).strip(), f"{field['name']} has no meaning"
        assert str(field.get("evidence", "")).strip(), f"{field['name']} has no evidence"
