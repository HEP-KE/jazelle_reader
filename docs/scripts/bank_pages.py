"""Write the field tables, evidence boxes and byte maps of the bank pages.

Each bank is described by one file in ``docs/data/banks/``. For a bank the reader decodes,
the file lists the fields of each block with offset, type, meaning and the basis of the
meaning. For a bank decoded from the data in the bank lab, a block names its spec in
``tools/bank_lab/specs/``, which gives offset, type, label, meaning and evidence of each
field, and the file adds only what the site needs besides: the Python name of a field and
the caveats about it.

In every page under ``docs/book/`` the script fills these markers:

- ``<!-- generated:bank NAME -->`` ... ``<!-- /generated:bank NAME -->`` with the field
  table of bank NAME, its caption and its caveats;
- ``<!-- generated:evidence NAME -->`` ... ``<!-- /generated:evidence NAME -->`` with a
  collapsible box that gives the evidence for each field of a bank decoded in the lab;
- ``<!-- generated:labels NAME ... -->`` ... ``<!-- /generated:labels -->`` with a table of
  the fields and bytes of each block of the named lab banks, by label.

It also draws the byte map of every bank with fields into ``docs/book/figures/``.

Usage: ``python docs/scripts/bank_pages.py [--check]``. With ``--check`` nothing is
written, and the exit status is 1 if a page or a figure is out of date.
"""

from __future__ import annotations

import argparse
import os
import re
import sys
from dataclasses import dataclass, field
from html import escape
from pathlib import Path
from typing import Any

import yaml

# ---- Paths ---------------------------------------------------------------------------
REPO_DIR = Path(__file__).resolve().parents[2]
BANKS_DIR = REPO_DIR / "docs" / "data" / "banks"
SPEC_DIR = REPO_DIR / "tools" / "bank_lab" / "specs"
BOOK_DIR = REPO_DIR / "docs" / "book"
FIGURES_DIR = BOOK_DIR / "figures"
FIGURE_PREFIX = "bank-"

# ---- Field types ---------------------------------------------------------------------
# Type code -> (bytes, words in the Type column). The codes are those of the bank-lab
# specs, tools/bank_lab/bank_lab/verify.py (type_width); the words are explained on the
# help page, docs/book/help.md (section "Types").
TYPES: dict[str, tuple[int, str]] = {
    "i2": (2, "int16"),
    "u2": (2, "uint16"),
    "i4": (4, "int32"),
    "u4": (4, "uint32"),
    "f4": (4, "VAX F float"),
    "bits16": (2, "16 bits"),
    "bits32": (4, "32 bits"),
    "date8": (8, "VAX date"),
    "ascii8": (8, "8 characters"),
}

# ---- Basis of a meaning --------------------------------------------------------------
# Basis -> (words in the Basis column, legend of the byte map, theme colour). The labels
# confirmed, plausible and unknown are those of the bank-lab specs
# (tools/bank_lab/bank_lab/config.py, FIELD_LABELS); the others say where the meaning of a
# reader field is documented. docs/book/help.md (section "Basis") defines all of them.
BASES: dict[str, tuple[str, str, str]] = {
    "confirmed": ("confirmed", "confirmed", "box-example"),
    "plausible": ("plausible", "plausible", "box-remark"),
    "unknown": ("unknown", "unknown", "ink-3"),
    "template": ("template", "documented meaning", "box-definition"),
    "memo": ("memo", "documented meaning", "box-definition"),
    "paper": ("paper", "documented meaning", "box-definition"),
    "reader": ("reader only", "meaning from the reader only", "accent"),
    "none": ("not documented", "not documented", "ink-3"),
}
LAB_LABELS = ("confirmed", "plausible", "unknown")
NOT_READ = "not read"

# ---- Record kinds --------------------------------------------------------------------
# Record kind of a spec's ``kinds`` -> words in the Records column. The kinds are those of
# tools/bank_lab/bank_lab/config.py (RECORD_KINDS).
KIND_NAMES = {"data": "data", "mc": "MC"}

# ---- Markers -------------------------------------------------------------------------
TABLE_MARKER = re.compile(
    r"(<!-- generated:bank (\w+) -->\n)(.*?)(<!-- /generated:bank \2 -->)", re.DOTALL
)
EVIDENCE_MARKER = re.compile(
    r"(<!-- generated:evidence (\w+) -->\n)(.*?)(<!-- /generated:evidence \2 -->)",
    re.DOTALL,
)
LABELS_MARKER = re.compile(
    r"(<!-- generated:labels ([\w ]+?) -->\n)(.*?)(<!-- /generated:labels -->)",
    re.DOTALL,
)
# Characters that Markdown would read as markup inside a table cell or a list item.
MARKDOWN_ESCAPES = str.maketrans({"|": r"\|", "*": r"\*", "$": r"\$", "<": "&lt;"})

# ---- Theme colours -------------------------------------------------------------------
# Light-scheme values of bookspine 0.4.0, src/bookspine/static/book.css, :root block:
# https://github.com/AlkaidCheng/bookspine/blob/v0.4.0/src/bookspine/static/book.css
# A figure inlined in a page takes the page's values, so it follows the colour scheme.
TOKENS: dict[str, str] = {
    "ink": "#1d1b17",
    "ink-2": "#4a463f",
    "ink-3": "#7a756b",
    "rule": "#ddd8cc",
    "accent": "#7f2e2a",
    "box-definition": "#2f5d7c",
    "box-example": "#3f6b3f",
    "box-remark": "#7a6a3b",
}

# ---- Byte-map geometry (px) ----------------------------------------------------------
BYTE_WIDTH = 20.0
ROW_BYTES = 32
ROW_HEIGHT = 26.0
LEFT_MARGIN = 54.0  # room for the offset labels
CHAR_WIDTH = 5.6  # width of one character of a 9 px label
LEGEND_CHAR_WIDTH = 5.4  # width of one character of a 10 px legend entry
NUMBER_NOTE = (
    "A box too narrow for its field name shows the field's row number in the table."
)
NUMBER_NOTE_HEIGHT = 14.0
MAP_STYLE = """
    .cell { stroke-width: 0.8; }
    .nm { fill: var(--ink, #1d1b17); font-size: 9px; text-anchor: middle; }
    .off { fill: var(--ink-3, #7a756b); font-size: 9px; text-anchor: end; }
    .blk { fill: var(--ink-2, #4a463f); font-size: 10.5px; font-weight: 600; }
    .lg { fill: var(--ink-2, #4a463f); font-size: 10px; }
    .grid { stroke: var(--rule, #ddd8cc); stroke-width: 0.6; }
"""


@dataclass
class Field:
    """One field of a block, as the tables and byte maps show it."""

    name: str
    offset: int
    type: str
    basis: str
    meaning: str = ""
    count: int | str = 1
    optional: bool = False
    doubt: str = ""
    bits: list[dict[str, Any]] = field(default_factory=list)
    python: list[str] | None = None  # keys in the reader's output; None if not read
    detail: str = ""  # the full spec meaning, when the table shows a summary
    evidence: str = ""

    @property
    def size(self) -> int:
        """Bytes of the field; an array of variable length counts one element."""
        width = TYPES[self.type][0]
        return width * self.count if isinstance(self.count, int) else width


@dataclass
class Block:
    """A fixed layout repeated in a bank: an entry, a header, a pass of a relation table."""

    name: str
    size: int | str
    fields: list[Field]
    repeat: str = ""
    id_word: bool = False
    unread_tail: int = 0  # bytes at the end of the entry that no field holds
    kinds: tuple[str, ...] = ()  # record kinds of a block decoded in the lab
    reader: str | None = None  # the reader's class for the block, if not the bank's
    derived: dict[str, str] = field(default_factory=dict)  # its keys that no field holds

    @property
    def extent(self) -> int:
        """Bytes the byte map draws: the size, or the end of the last field."""
        if isinstance(self.size, int):
            return self.size
        return max((f.offset + f.size for f in self.fields), default=0)


@dataclass
class Bank:
    """A bank family with its blocks, as one file of ``docs/data/banks/`` describes it."""

    name: str
    blocks: list[Block]
    reader: str | None = None  # the reader's class for the bank, if it reads it
    derived: dict[str, str] = field(
        default_factory=dict
    )  # its keys that no field holds
    caption: str = ""
    title: str = ""  # the name in the label summary, when it differs from the bank name

    @property
    def fields(self) -> list[Field]:
        return [f for block in self.blocks for f in block.fields]

    @property
    def from_lab(self) -> bool:
        return all(f.basis in LAB_LABELS for f in self.fields)


# ---- Loading -------------------------------------------------------------------------


def python_keys(entry: dict[str, Any], name: str) -> list[str] | None:
    """The reader's keys for a field: its own name unless ``python`` says otherwise."""
    if "python" not in entry:
        return [name]
    value = entry["python"]
    if value is None:
        return None
    return [value] if isinstance(value, str) else list(value)


def reader_field(entry: dict[str, Any]) -> Field:
    return Field(
        name=entry["name"],
        offset=entry["offset"],
        type=entry["type"],
        basis=entry.get("basis", "none"),
        meaning=entry.get("meaning", ""),
        count=entry.get("count", 1),
        optional=entry.get("optional", False),
        doubt=entry.get("doubt", ""),
        bits=entry.get("bits", []),
        python=python_keys(entry, entry["name"]),
    )


def read_spec(spec_name: str) -> dict[str, Any]:
    return yaml.safe_load((SPEC_DIR / f"{spec_name}.yaml").read_text(encoding="utf-8"))


def spec_fields(
    spec: dict[str, Any], extras: dict[str, Any], bank_name: str
) -> list[Field]:
    """Fields of a bank-lab spec, with the site's additions from ``extras``."""
    names = {f["name"] for f in spec["fields"]}
    unknown = sorted(set(extras) - names)
    if unknown:
        raise SystemExit(
            f"{bank_name}: {spec['block']} has no field {', '.join(unknown)}"
        )
    fields = []
    for entry in spec["fields"]:
        extra = extras.get(entry["name"], {})
        summary = entry.get("summary", "")
        fields.append(
            Field(
                name=entry["name"],
                offset=entry["offset"],
                type=entry["type"],
                basis=entry["label"],
                meaning=summary or entry["meaning"],
                detail=entry["meaning"] if summary else "",
                evidence=entry["evidence"],
                doubt=extra.get("doubt", ""),
                python=python_keys(extra, entry["name"]),
            )
        )
    return fields


def load_bank(path: Path) -> Bank:
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    blocks = []
    for entry in data["blocks"]:
        kinds: tuple[str, ...] = ()
        if "spec" in entry:
            spec = read_spec(entry["spec"])
            fields = spec_fields(spec, entry.get("fields") or {}, path.stem)
            size: int | str = max(f.offset + f.size for f in fields)
            kinds = tuple(spec["kinds"])
        else:
            fields = [reader_field(f) for f in entry["fields"]]
            size = entry["size"]
        blocks.append(
            Block(
                name=entry["name"],
                size=size,
                fields=fields,
                repeat=entry.get("repeat", ""),
                id_word=entry.get("id_word", False),
                unread_tail=entry.get("unread_tail", 0),
                kinds=kinds,
                reader=entry.get("reader"),
                derived=entry.get("derived") or {},
            )
        )
    return Bank(
        name=path.stem,
        blocks=blocks,
        reader=data.get("reader"),
        derived=data.get("derived") or {},
        caption=data.get("caption", ""),
        title=data.get("title", ""),
    )


def load_banks() -> dict[str, Bank]:
    return {path.stem: load_bank(path) for path in sorted(BANKS_DIR.glob("*.yaml"))}


# ---- Tables --------------------------------------------------------------------------


def markdown_text(text: str) -> str:
    """One line of plain text, safe in a table cell or a list item."""
    return " ".join(str(text).split()).translate(MARKDOWN_ESCAPES)


def bits_text(bits: list[dict[str, Any]]) -> str:
    """The bit assignments of a field, as '; bit 0: name: meaning; bits 1-3: ...'."""
    parts = []
    for bit in bits:
        where = str(bit["bits"])
        name, meaning = bit.get("name", ""), bit.get("meaning", "")
        label = (
            f"{name}: {meaning}"
            if name and meaning and name not in meaning
            else meaning or name
        )
        word = "bit" if where.isdigit() or where.startswith("mask bit") else "bits"
        parts.append(f"{word} {where}: {label}")
    return "; ".join(parts)


def type_text(item: Field) -> str:
    words = TYPES[item.type][1]
    if isinstance(item.count, str):
        return f"{words}, {item.count}"
    return f"{item.count} x {words}" if item.count != 1 else words


def python_text(item: Field) -> str:
    if item.python is None:
        return NOT_READ
    return ", ".join(f"`{key}`" for key in item.python)


def shows_python(bank: Bank) -> bool:
    """Whether the table needs a Python column: the reader names some field otherwise."""
    return bank.reader is not None and any(f.python != [f.name] for f in bank.fields)


def field_table(bank: Bank) -> str:
    """The field table of a bank, numbered as in its byte map, with caption and caveats."""
    python = shows_python(bank)
    columns = (
        ["#", "Offset", "Type", "Field"]
        + (["Python"] if python else [])
        + ["Meaning", "Basis"]
    )
    lines = ["| " + " | ".join(columns) + " |", "|" + "---|" * len(columns)]
    doubts: dict[str, list[str]] = {}  # caveat -> fields, in table order
    multi = len(bank.blocks) > 1
    number = 0
    for block in bank.blocks:
        for item in block.fields:
            number += 1
            meaning = markdown_text(item.meaning) or BASES["none"][0]
            if item.bits:
                bits = markdown_text(bits_text(item.bits))
                meaning = bits if not item.meaning else f"{meaning.rstrip('.')}; {bits}"
            where = f"{block.name} +{item.offset}" if multi else f"+{item.offset}"
            if item.optional:
                where += " (if stored)"
            cells = [str(number), where, type_text(item), f"`{item.name}`"]
            if python:
                cells.append(python_text(item))
            cells += [meaning, BASES[item.basis][0]]
            lines.append("| " + " | ".join(cells) + " |")
            doubt = markdown_text(item.doubt)
            if doubt and item.name not in doubts.setdefault(doubt, []):
                doubts[doubt].append(item.name)
    caption = bank.caption or f"Fields of {bank.name}."
    text = "\n".join(lines) + f"\n\nTable: {caption}\n\n"
    if doubts:
        notes = [
            f"- {', '.join(f'`{n}`' for n in names)}: {doubt}"
            for doubt, names in doubts.items()
        ]
        text += "Caveats:\n\n" + "\n".join(notes) + "\n\n"
    return text


def evidence_box(bank: Bank) -> str:
    """A collapsible box with the evidence for each field of a bank decoded in the lab."""
    if not bank.from_lab:
        raise SystemExit(
            f"{bank.name}: an evidence box needs a bank decoded in the lab"
        )
    lines = ['??? note "Evidence for each field"']
    multi = len(bank.blocks) > 1
    for block in bank.blocks:
        if multi:
            lines += [f"    {block.name.capitalize()}:", ""]
        for item in block.fields:
            text = f"`{item.name}`, {item.basis}"
            if item.detail:
                text += f". {markdown_text(item.detail).rstrip('.')}"
            lines.append(f"    - {text}: {markdown_text(item.evidence)}")
        lines.append("")
    return "\n".join(lines) + "\n"


def label_counts(block: Block) -> dict[str, tuple[int, int]]:
    """Number of fields and their bytes in a block, for each lab label."""
    counts = dict.fromkeys(LAB_LABELS, (0, 0))
    for item in block.fields:
        fields, size = counts[item.basis]
        counts[item.basis] = (fields + 1, size + item.size)
    return counts


def count_text(fields: int, size: int) -> str:
    return f"{fields} ({size} B)" if fields else "0"


def label_table(banks: list[Bank], links: dict[str, str]) -> str:
    """Fields and bytes of each block of the lab banks, by label, with a total."""
    columns = ["Block", "Records", "Bytes", *LAB_LABELS]
    lines = ["| " + " | ".join(columns) + " |", "|" + "---|" * len(columns)]
    totals = dict.fromkeys(LAB_LABELS, (0, 0))
    total_size = 0
    for bank in banks:
        for block in bank.blocks:
            name = f"[{bank.title or bank.name}]({links[bank.name]})"
            if len(bank.blocks) > 1:
                name += f" {block.name}"
            records = " and ".join(KIND_NAMES[kind] for kind in block.kinds)
            counts = label_counts(block)
            cells = [name, records, str(block.extent)]
            cells += [count_text(*counts[label]) for label in LAB_LABELS]
            lines.append("| " + " | ".join(cells) + " |")
            total_size += block.extent
            for label in LAB_LABELS:
                fields, size = counts[label]
                totals[label] = (totals[label][0] + fields, totals[label][1] + size)
    cells = ["All blocks", "", str(total_size)]
    cells += [count_text(*totals[label]) for label in LAB_LABELS]
    lines.append("| " + " | ".join(cells) + " |")
    caption = (
        "Fields of the blocks decoded from the data, by label. A label column gives the "
        "number of fields and, in parentheses, their bytes."
    )
    return "\n".join(lines) + f"\n\nTable: {caption}\n\n"


def fill_page(
    text: str, banks: dict[str, Bank], page: Path, table_pages: dict[str, Path]
) -> str:
    """Fill the markers of one page; `table_pages` gives the page of each field table."""

    def lookup(name: str) -> Bank:
        if name not in banks:
            raise SystemExit(f"{page}: no bank {name} in {BANKS_DIR}")
        return banks[name]

    def summary(names: list[str]) -> str:
        listed = [lookup(name) for name in names]
        if not all(bank.from_lab and bank.name in table_pages for bank in listed):
            raise SystemExit(
                f"{page}: the label summary lists a bank not decoded in the lab"
            )
        links = {
            bank.name: Path(
                os.path.relpath(table_pages[bank.name], page.parent)
            ).as_posix()
            for bank in listed
        }
        return label_table(listed, links)

    text = TABLE_MARKER.sub(lambda m: m[1] + field_table(lookup(m[2])) + m[4], text)
    text = EVIDENCE_MARKER.sub(lambda m: m[1] + evidence_box(lookup(m[2])) + m[4], text)
    return LABELS_MARKER.sub(lambda m: m[1] + summary(m[2].split()) + m[4], text)


# ---- Byte maps -----------------------------------------------------------------------


def color(token: str) -> str:
    """The CSS value of a theme colour, with its light-scheme value as fallback."""
    return f"var(--{token}, {TOKENS[token]})"


def num(value: float) -> str:
    """A coordinate with at most two decimals, so that a rerun writes identical bytes."""
    text = f"{value:.2f}".rstrip("0").rstrip(".")
    return "0" if text in ("-0", "") else text


def map_label(item: Field) -> str:
    """The name a field carries in the byte map, with its count when it is an array."""
    if isinstance(item.count, int) and item.count > 1:
        return f"{item.name}[{item.count}]"
    return item.name


def label_fits(item: Field) -> bool:
    """Whether the field's name fits in the first box of the field."""
    length = 4 if item.optional else item.size
    width = min(length, ROW_BYTES - item.offset % ROW_BYTES) * BYTE_WIDTH
    return len(map_label(item)) * CHAR_WIDTH + 6 <= width


def block_title(block: Block) -> str:
    title = block.name
    if block.repeat:
        title += f"  (repeated: {block.repeat})"
    title += (
        f"  - {block.size} bytes"
        if isinstance(block.size, int)
        else f"  - {block.size}"
    )
    if block.id_word:
        title += "; a 4-byte id precedes each entry"
    return title


def byte_map(bank: Bank) -> str:
    """The SVG byte map of a bank: one box per field, coloured by the basis of its meaning."""
    elements: list[str] = []

    def text(x: float, y: float, content: str, cls: str) -> None:
        elements.append(
            f'<text class="{cls}" x="{num(x)}" y="{num(y)}">{escape(content, quote=False)}</text>'
        )

    def rect(
        x: float, y: float, w: float, h: float, token: str, opacity: str, dash: str = ""
    ) -> None:
        elements.append(
            f'<rect class="cell" x="{num(x)}" y="{num(y)}" width="{num(w)}" height="{num(h)}" '
            f'fill="{color(token)}" fill-opacity="{opacity}" stroke="{color(token)}"{dash}/>'
        )

    heights = [
        22 + max(1, -(-block.extent // ROW_BYTES)) * ROW_HEIGHT + 10
        for block in bank.blocks
    ]
    numbered = not all(label_fits(f) for f in bank.fields)
    width = LEFT_MARGIN + ROW_BYTES * BYTE_WIDTH + 10
    legend_y = sum(heights) + 14
    height = sum(heights) + 34 + (NUMBER_NOTE_HEIGHT if numbered else 0)
    legend: dict[str, str] = {}  # legend text -> colour, in order of BASES
    y = 4.0
    number = 0
    for block, block_height in zip(bank.blocks, heights):
        text(LEFT_MARGIN, y + 13, block_title(block), "blk")
        top = y + 20
        for row in range(max(1, -(-block.extent // ROW_BYTES))):
            row_top = top + row * ROW_HEIGHT
            text(LEFT_MARGIN - 6, row_top + 16, f"+{row * ROW_BYTES}", "off")
            for tick in range(0, ROW_BYTES + 1, 4):
                if row * ROW_BYTES + tick <= block.extent:
                    x = LEFT_MARGIN + tick * BYTE_WIDTH
                    elements.append(
                        f'<line class="grid" x1="{num(x)}" y1="{num(row_top)}" '
                        f'x2="{num(x)}" y2="{num(row_top + 4)}"/>'
                    )
        for item in block.fields:
            number += 1
            _, legend_text, token = BASES[item.basis]
            legend[legend_text] = token
            label = map_label(item) if label_fits(item) else str(number)
            length = 4 if item.optional else item.size
            dash = ' stroke-dasharray="3 2"' if item.optional else ""
            # A field may wrap over the end of a row: one box per row it touches.
            position, first = item.offset, True
            while position < item.offset + length:
                row, column = divmod(position, ROW_BYTES)
                span = min(item.offset + length - position, ROW_BYTES - column)
                x = LEFT_MARGIN + column * BYTE_WIDTH
                row_top = top + row * ROW_HEIGHT
                rect(
                    x + 0.5,
                    row_top + 0.5,
                    span * BYTE_WIDTH - 1,
                    ROW_HEIGHT - 3,
                    token,
                    "0.16",
                    dash,
                )
                if first:
                    text(x + span * BYTE_WIDTH / 2, row_top + 15.5, label, "nm")
                    first = False
                position += span
        y += block_height
    x = LEFT_MARGIN
    order = [entry[1] for entry in BASES.values()]
    for legend_text in sorted(legend, key=order.index):
        rect(x, legend_y, 10, 10, legend[legend_text], "0.3")
        text(x + 14, legend_y + 9, legend_text, "lg")
        x += 14 + len(legend_text) * LEGEND_CHAR_WIDTH + 18
    if numbered:
        text(LEFT_MARGIN, legend_y + 9 + NUMBER_NOTE_HEIGHT + 2, NUMBER_NOTE, "lg")
    body = "\n  ".join(elements)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {num(width)} {num(height)}">\n'
        f"  <style>{MAP_STYLE}  </style>\n  {body}\n</svg>\n"
    )


def figure_path(name: str) -> Path:
    return FIGURES_DIR / f"{FIGURE_PREFIX}{name.lower().replace('_', '-')}.svg"


# ---- Main ----------------------------------------------------------------------------


def outputs(banks: dict[str, Bank]) -> dict[Path, str]:
    """Every file the script writes, with its expected content."""
    expected: dict[Path, str] = {}
    texts = {
        page: page.read_text(encoding="utf-8")
        for page in sorted(BOOK_DIR.rglob("*.md"))
    }
    table_pages: dict[str, Path] = {}
    for page, text in texts.items():
        for match in TABLE_MARKER.finditer(text):
            table_pages.setdefault(match[2], page)
    for page, text in texts.items():
        expected[page] = fill_page(text, banks, page, table_pages)
    for bank in banks.values():
        if any(block.fields for block in bank.blocks):
            expected[figure_path(bank.name)] = byte_map(bank)
    return expected


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument(
        "--check",
        action="store_true",
        help="write nothing; exit 1 if an output is out of date",
    )
    args = parser.parse_args(argv)
    stale = []
    for path, content in outputs(load_banks()).items():
        if path.exists() and path.read_text(encoding="utf-8") == content:
            continue
        stale.append(path.relative_to(REPO_DIR))
        if not args.check:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")
    if args.check and stale:
        print("out of date, run python docs/scripts/bank_pages.py:", *stale, sep="\n  ")
        return 1
    for path in [] if args.check else stale:
        print(f"wrote {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
