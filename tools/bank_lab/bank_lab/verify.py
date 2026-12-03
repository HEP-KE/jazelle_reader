"""Decode a block with a layout spec and test the spec's expectations.

A spec is a YAML file describing one block::

    bank: MCBEAM
    block: MCBEAM            # a key of blocks.BLOCK_SIZES
    kinds: [mc]              # optional: restrict to data and/or mc records
    fields:
      - {name: label, offset: 0, type: ascii8, label: confirmed,
         meaning: "bank name", evidence: "..."}
      - {name: ip_x, offset: 8, type: f4, label: plausible}
    expectations:
      - {id: name, kind: allowed, field: label, values: ["XBEAM   "]}
      - {id: ip, kind: equals, left: "f.ip_x", right: "ctx.mchead_ipx", tol: 1.0e-6}
      - {id: beam, kind: range, field: e_minus, min: 40, max: 50}
      - {id: same_in_run, kind: constant_within, field: ecm, group: run}
      - {id: mass, kind: relation, expr: "np.abs(f.e - np.abs(f.pz)) < 1e-3"}
      - {id: dir, kind: correlation, x: "f.x_cth", y: "lookup('phklus_cth', f.klus_id)",
         min_abs_r: 0.5}

Field types: ``i2``, ``u2``, ``i4``, ``u4``, ``f4`` (VAX F-float), ``bits16``,
``bits32`` and ``asciiN``. Expressions see ``np``, ``f`` (decoded fields plus
entry keys), ``ctx`` (record-level context per entry), ``lookup(column, ids)``
(value of a per-record list column at the matching bank id),
``parent_raw(offset, type)`` (a field of the parent entry, for PHVXOV hits and
PHWMC pairs) and ``record_list(column)``. The verifier loads the context
families and computes the thrust only when an expression names them.
Expressions run as Python with numpy in scope, so a spec is code: verify only
specs you trust.

Deterministic expectations pass when at least ``min_pass`` (default 0.999) of
the entries satisfy them. A correlation passes when ``|r| >= min_abs_r`` and
``|r|`` is at least five times the correlation after shuffling ``y``.

Usage::

    python -m bank_lab.verify SPEC [--sample working|holdout] [--sample-dir DIR] [--out PATH]
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

from . import vax
from .blocks import (
    BLOCK_SIZES,
    CONTEXT_FAMILIES,
    PARENT_BLOCK,
    Entries,
    entries,
    load_sample,
    run_key,
    words,
)
from .config import (
    DEFAULT_MIN_ABS_R,
    DEFAULT_MIN_PASS,
    NULL_RATIO,
    PHBM_ANCHOR_OFFSETS,
    SHUFFLE_SEED,
    THRUST_ITERATIONS,
    THRUST_SEEDS,
    LabConfig,
    config_with,
)


def decode_field(data: np.ndarray, offset: int, type_name: str) -> np.ndarray:
    """Decode one field of every entry."""
    if type_name in ("i2", "u2", "bits16"):
        return words(data, offset, 2, signed=type_name == "i2")
    if type_name in ("i4", "u4", "bits32"):
        return words(data, offset, 4, signed=type_name == "i4")
    if type_name == "f4":
        return vax.decode_f(words(data, offset, 4, signed=False))[0].astype(np.float64)
    match = re.fullmatch(r"ascii(\d+)", type_name)
    if match:
        width = int(match.group(1))
        return np.array([bytes(r).decode("latin-1") for r in data[:, offset:offset + width]])
    raise ValueError(f"unknown field type {type_name!r}")


def type_width(type_name: str) -> int:
    """Byte width of a field type."""
    if type_name in ("i2", "u2", "bits16"):
        return 2
    if type_name in ("i4", "u4", "bits32", "f4"):
        return 4
    return int(type_name.removeprefix("ascii"))


def thrust_axis(px: np.ndarray, py: np.ndarray, pz: np.ndarray) -> tuple[np.ndarray, float]:
    """Thrust axis and value of one event by iterating from the hardest particles."""
    momenta = np.c_[px, py, pz]
    total = np.linalg.norm(momenta, axis=1).sum()
    if len(momenta) < 2 or total == 0:
        return np.full(3, np.nan), np.nan
    best_axis, best_value = np.full(3, np.nan), -1.0
    for seed in np.argsort(-np.linalg.norm(momenta, axis=1))[:THRUST_SEEDS]:
        axis = momenta[seed] / np.linalg.norm(momenta[seed])
        for _ in range(THRUST_ITERATIONS):
            new = (np.sign(momenta @ axis)[:, None] * momenta).sum(axis=0)
            norm = np.linalg.norm(new)
            if norm == 0:
                break
            axis = new / norm
        value = np.abs(momenta @ axis).sum() / total
        if value > best_value:
            best_axis, best_value = axis, value
    return best_axis, best_value


def record_context(sample: pd.DataFrame, need_thrust: bool) -> pd.DataFrame:
    """Record-level context: keys, counts, MCHEAD, PHBM anchors and optionally thrust."""
    ctx = pd.DataFrame(index=sample.index)
    for column in sample.columns:
        if column in ("run", "event", "evttype", "trigger", "kind", "file") or column.startswith("n_"):
            ctx[column] = sample[column]
    for column in [c for c in sample.columns if c.startswith("mchead_")]:
        ctx[column] = sample[column].map(lambda v: v[0] if len(v) else np.nan)
    phbm = entries(sample, "PHBM")
    phbm_rows = phbm.keys["row"].to_numpy()
    for name, offset in PHBM_ANCHOR_OFFSETS.items():
        ctx[f"phbm_{name}"] = np.nan
        ctx.loc[phbm_rows, f"phbm_{name}"] = decode_field(phbm.data, offset, "f4")
    if need_thrust:
        axes = [thrust_axis(np.asarray(r.phpsum_px), np.asarray(r.phpsum_py), np.asarray(r.phpsum_pz))
                for r in sample.itertuples()]
        ctx["thrust_x"] = [a[0][0] for a in axes]
        ctx["thrust_y"] = [a[0][1] for a in axes]
        ctx["thrust_z"] = [a[0][2] for a in axes]
        ctx["thrust"] = [a[1] for a in axes]
    return ctx


class ExpressionScope:
    """Names that expectation expressions can use, for the entries of one block."""

    def __init__(self, sample: pd.DataFrame, ent: Entries, fields: pd.DataFrame, ctx: pd.DataFrame):
        self.sample, self.ent, self.fields = sample, ent, fields
        self.ctx = ctx.loc[ent.keys["row"].to_numpy()].reset_index(drop=True)
        self._parent: Entries | None = None

    def lookup(self, column: str, ids: np.ndarray) -> np.ndarray:
        """Value of per-record list ``column`` at the bank whose id equals ``ids``."""
        family = column.split("_", 1)[0]
        tables: dict[int, dict[int, object]] = {}
        out = np.full(len(ids), np.nan)
        for i, (row, wanted) in enumerate(zip(self.ent.keys["row"].to_numpy(), np.asarray(ids))):
            if row not in tables:
                tables[row] = dict(zip(self.sample.at[row, f"{family}_id"], self.sample.at[row, column]))
            value = tables[row].get(int(wanted), np.nan)
            out[i] = value if np.isscalar(value) else np.nan
        return out

    def record_list(self, column: str) -> np.ndarray:
        """Per-entry list from a per-record list column."""
        return self.sample[column].loc[self.ent.keys["row"].to_numpy()].to_numpy()

    def parent_raw(self, offset: int, type_name: str) -> np.ndarray:
        """Field of each entry's parent entry (PHVXOV hits, PHWMC pairs)."""
        if self._parent is None:
            self._parent = entries(self.sample, PARENT_BLOCK[self.ent.block])
        parent = self._parent
        index = {(r, e): i for i, (r, e) in enumerate(zip(parent.keys["row"], parent.keys["entry"]))}
        positions = [index[(r, p)] for r, p in zip(self.ent.keys["row"], self.ent.keys["parent"])]
        return decode_field(parent.data[positions], offset, type_name)

    def eval(self, expression: str) -> np.ndarray:
        """Evaluate an expectation expression."""
        names = {"np": np, "f": self.fields, "ctx": self.ctx, "lookup": self.lookup,
                 "record_list": self.record_list, "parent_raw": self.parent_raw}
        return np.asarray(eval(expression, {"__builtins__": {}}, names))


def check(expectation: dict, scope: ExpressionScope) -> dict[str, object]:
    """Evaluate one expectation; return its outcome."""
    kind = expectation["kind"]
    min_pass = expectation.get("min_pass", DEFAULT_MIN_PASS)
    outcome: dict[str, object] = {"id": expectation.get("id", kind), "kind": kind}
    if kind == "correlation":
        x = scope.eval(expectation["x"]).astype(float)
        y = scope.eval(expectation["y"]).astype(float)
        good = np.isfinite(x) & np.isfinite(y)
        r = float(np.corrcoef(x[good], y[good])[0, 1]) if good.sum() > 2 else np.nan
        shuffled = np.random.default_rng(SHUFFLE_SEED).permutation(y[good])
        r_null = float(np.corrcoef(x[good], shuffled)[0, 1]) if good.sum() > 2 else np.nan
        outcome.update(n=int(good.sum()), r=r, r_null=r_null,
                       passed=bool(abs(r) >= expectation.get("min_abs_r", DEFAULT_MIN_ABS_R)
                                   and abs(r) >= NULL_RATIO * abs(r_null)))
        return outcome
    if kind == "range":
        values = scope.fields[expectation["field"]].to_numpy()
        ok = (values >= expectation["min"]) & (values <= expectation["max"])
    elif kind == "allowed":
        ok = np.isin(scope.fields[expectation["field"]].to_numpy(), expectation["values"])
    elif kind == "equals":
        left, right = scope.eval(expectation["left"]), scope.eval(expectation["right"])
        ok = np.abs(left.astype(float) - right.astype(float)) <= expectation.get("tol", 0)
    elif kind == "constant_within":
        group = {"record": scope.ent.keys["row"], "run": run_key(scope.ent.keys),
                 "file": scope.ent.keys["file"]}[expectation["group"]]
        frame = pd.DataFrame({"v": scope.fields[expectation["field"]].to_numpy(), "g": group.to_numpy()})
        ok = (frame.groupby("g")["v"].transform("nunique") == 1).to_numpy()
    elif kind == "relation":
        ok = scope.eval(expectation["expr"]).astype(bool)
    else:
        raise ValueError(f"unknown expectation kind {kind!r}")
    fraction = float(np.mean(ok)) if len(ok) else float("nan")
    outcome.update(n=len(ok), pass_fraction=fraction, passed=bool(fraction >= min_pass))
    return outcome


def coverage(fields: list[dict], size: int) -> tuple[list[tuple[int, int]], list[tuple[int, int]]]:
    """Uncovered byte ranges and overlapping byte ranges of a field list."""
    owner = np.zeros(size, dtype=int)
    for field in fields:
        start = field["offset"]
        owner[start:start + type_width(field["type"])] += 1

    def ranges(mask: np.ndarray) -> list[tuple[int, int]]:
        out, start = [], None
        for i, flag in enumerate(list(mask) + [False]):
            if flag and start is None:
                start = i
            elif not flag and start is not None:
                out.append((start, i))
                start = None
        return out

    return ranges(owner == 0), ranges(owner > 1)


EXPRESSION_KEYS = ("left", "right", "expr", "x", "y")
"""Expectation keys whose values are expressions."""


def spec_context(spec: dict) -> tuple[tuple[str, ...], bool]:
    """Context a spec's expressions use.

    Returns
    -------
    families : tuple of str
        Context families to load: MCHEAD, every family whose columns an
        expression names, and PHPSUM if the thrust is needed.
    uses_thrust : bool
        Whether an expression uses the thrust context.
    """
    expressions = [str(expectation[key]) for expectation in spec.get("expectations", [])
                   for key in EXPRESSION_KEYS if key in expectation]
    uses_thrust = any("thrust" in text for text in expressions)
    families = {"mchead"} | {family for family in CONTEXT_FAMILIES
                             if any(f"{family}_" in text for text in expressions)}
    if uses_thrust:
        families.add("phpsum")
    return tuple(sorted(families)), uses_thrust


def run(spec_path: Path, sample_name: str, config: LabConfig | None = None) -> str:
    """Verify one spec on one sample and return a markdown report."""
    spec = yaml.safe_load(spec_path.read_text())
    families, uses_thrust = spec_context(spec)
    sample = load_sample(sample_name, config, families=families)
    if spec.get("kinds"):
        sample = sample[sample["kind"].isin(spec["kinds"])]
    ent = entries(sample, spec["block"])
    fields = pd.DataFrame({f["name"]: decode_field(ent.data, f["offset"], f["type"]) for f in spec["fields"]})
    fields = pd.concat([ent.keys.reset_index(drop=True), fields], axis=1)
    scope = ExpressionScope(sample, ent, fields, record_context(sample, uses_thrust))

    lines = [f"# {spec['bank']} / {spec['block']} on the {sample_name} sample",
             "", f"{len(ent.data)} entries of {BLOCK_SIZES[spec['block']]} bytes.", ""]
    if ent.n_skipped:
        lines[2] += f" {ent.n_skipped} entries run past their record's bytes and are left out."
    uncovered, overlaps = coverage(spec["fields"], BLOCK_SIZES[spec["block"]])
    lines += [f"Uncovered bytes: {uncovered or 'none'}. Overlapping bytes: {overlaps or 'none'}.", "",
              "| field | offset | type | label | min | median | max | n_unique |",
              "|---|---|---|---|---|---|---|---|"]
    for field in spec["fields"]:
        values = fields[field["name"]]
        numeric = pd.api.types.is_numeric_dtype(values)
        if numeric:
            low, middle, high = (f"{float(v):.7g}" for v in (values.min(), values.median(), values.max()))
        else:
            low, middle, high = "", repr(values.mode().iat[0]), ""
        lines.append(f"| {field['name']} | {field['offset']} | {field['type']} | {field.get('label', '')} | "
                     f"{low} | {middle} | {high} | {values.nunique()} |")
    lines += ["", "| expectation | kind | n | result | passed |", "|---|---|---|---|---|"]
    for expectation in spec.get("expectations", []):
        try:
            outcome = check(expectation, scope)
        except Exception as error:  # noqa: BLE001 - a broken expectation is reported, not fatal
            outcome = {"id": expectation.get("id", "?"), "kind": expectation.get("kind"), "n": 0,
                       "error": f"{type(error).__name__}: {error}", "passed": False}
        result = outcome.get("error") or (
            f"r={outcome['r']:.3f}, r_null={outcome['r_null']:.3f}" if outcome["kind"] == "correlation"
            else f"{outcome['pass_fraction']:.5f}")
        lines.append(f"| {outcome['id']} | {outcome['kind']} | {outcome['n']} | {result} | {outcome['passed']} |")
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> None:
    """Command-line entry point."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("spec", type=Path)
    parser.add_argument("--sample", default="working", choices=("working", "holdout"))
    parser.add_argument("--sample-dir", type=Path, help="default: LabConfig.sample_dir")
    parser.add_argument("--out", type=Path)
    args = parser.parse_args(argv)
    report = run(args.spec, args.sample, config_with(sample_dir=args.sample_dir))
    if args.out:
        args.out.write_text(report)
    print(report)


if __name__ == "__main__":
    main()
