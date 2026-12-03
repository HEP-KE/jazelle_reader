"""Tests of the spec checks and of the context a spec loads."""

import numpy as np
import pandas as pd
import pytest
from bank_lab.blocks import Entries
from bank_lab.verify import ExpressionScope, check, spec_context


def _scope(n_entries, fields, ctx_columns):
    rows = np.arange(n_entries) // 2
    keys = pd.DataFrame({"row": rows, "entry": np.arange(n_entries) % 2, "parent": -1, "file": "f",
                         "kind": "mc", "run": rows // 2, "event": rows, "index": rows})
    ent = Entries(block="MCBEAM", data=np.zeros((n_entries, 76), dtype=np.uint8), keys=keys)
    field_frame = pd.concat([keys, pd.DataFrame(fields)], axis=1)
    ctx = pd.DataFrame(ctx_columns, index=np.arange(rows.max() + 1))
    return ExpressionScope(pd.DataFrame(index=ctx.index), ent, field_frame, ctx)


def test_check_deterministic_kinds():
    scope = _scope(8, {"a": [1, 2, 3, 4, 5, 6, 7, 8], "c": [5, 5, 5, 5, 6, 6, 6, 6]},
                   {"ref": [1.0, 3.0, 5.0, 7.0]})
    assert check({"kind": "range", "field": "a", "min": 1, "max": 8}, scope)["passed"]
    outcome = check({"kind": "range", "field": "a", "min": 2, "max": 8}, scope)
    assert outcome["pass_fraction"] == pytest.approx(7 / 8) and not outcome["passed"]
    assert check({"kind": "allowed", "field": "c", "values": [5, 6]}, scope)["passed"]
    assert check({"kind": "equals", "left": "f.a", "right": "ctx.ref", "tol": 1}, scope)["passed"]
    assert not check({"kind": "equals", "left": "f.a", "right": "ctx.ref"}, scope)["passed"]
    assert check({"kind": "constant_within", "field": "c", "group": "run"}, scope)["passed"]
    assert not check({"kind": "constant_within", "field": "c", "group": "file"}, scope)["passed"]
    assert check({"kind": "relation", "expr": "f.a > 0"}, scope)["passed"]
    with pytest.raises(ValueError):
        check({"kind": "unknown"}, scope)


def test_check_correlation_against_the_shuffled_null():
    rng = np.random.default_rng(1)
    x = rng.normal(size=400)
    scope = _scope(400, {"x": x, "y": 2 * x + 0.1 * rng.normal(size=400),
                         "z": rng.normal(size=400)}, {"unused": np.zeros(200)})
    outcome = check({"kind": "correlation", "x": "f.x", "y": "f.y"}, scope)
    assert outcome["passed"] and outcome["r"] > 0.99 and abs(outcome["r_null"]) < 0.2
    assert not check({"kind": "correlation", "x": "f.x", "y": "f.z"}, scope)["passed"]


def test_spec_context_reads_expressions_only():
    spec = {"fields": [{"name": "phklus_id", "offset": 0, "type": "i4",
                        "evidence": "matches mcpart_id; thrust is unrelated"}],
            "expectations": [{"kind": "relation", "expr": "lookup('phchrg_imc', f.track) > 0"},
                             {"kind": "correlation", "x": "f.axis", "y": "ctx.thrust_z"}]}
    families, uses_thrust = spec_context(spec)
    assert families == ("mchead", "phchrg", "phpsum")
    assert uses_thrust
