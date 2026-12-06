"""Tests of the bank data behind the bank pages, against the pages, the bindings and the C++ readers."""

import re
from collections import Counter

import bank_pages
import pytest

BANKS = bank_pages.load_banks()
BINDINGS_PATH = bank_pages.REPO_DIR / "bindings" / "jazelle_cython.pyx"
CPP_DIR = bank_pages.REPO_DIR / "src"

# ---- C++ read statements ---------------------------------------------------------------
# DataBuffer and stream read methods -> type code, include/DataBuffer.hpp and
# include/JazelleStream.hpp of this repository.
READ_TYPES = {
    "readInt": "i4",
    "readFloat": "f4",
    "readShort": "i2",
    "readDate": "date8",
}
# `name = buffer.readX(o)`, `name = buffer.readX(offset + n)` or `name = stream.readX()`,
# optionally declaring `name` as a local variable that is unpacked afterwards.
READ_STATEMENT = re.compile(
    r"(?P<local>\b(?:u?int\d+_t|auto)\s+)?(?P<name>\w+)\s*=\s*(?:buffer|data|stream)\."
    r"(?P<method>read(?:Int|Float|Short|Date))\(\s*(?:o|offset(?:\s*\+\s*(?P<offset>\d+))?)?\s*\)"
)
READ_ARRAY = re.compile(
    r"(?:buffer|data)\.readFloats\(\s*o\s*,\s*(?P<name>\w+)\.data\(\)\s*,\s*(?P<count>\d+)\s*\)"
)
ADVANCE = re.compile(r"\bo\s*\+=\s*(?P<n>\d+)")
# Banks whose read function is a plain sequence of these statements, with its source file.
PARSED_SOURCES = {
    "MCHEAD": "banks/MCHEAD.cpp",
    "IEVENTH": "banks/IEVENTH.cpp",
    "PHPSUM": "banks/PHPSUM.cpp",
    "PHCHRG": "banks/PHCHRG.cpp",
    "PHKLUS": "banks/PHKLUS.cpp",
    "PHWIC": "banks/PHWIC.cpp",
    "PHKELID": "banks/PHKELID.cpp",
    "PHCRID": "banks/PHCRID.cpp",
}


def read_function(source: str) -> str:
    """The body of the first ``::read`` function in a C++ source."""
    start = source.index("{", source.index("::read("))
    depth = 0
    for index in range(start, len(source)):
        depth += {"{": 1, "}": -1}.get(source[index], 0)
        if depth == 0:
            return source[start : index + 1]
    raise ValueError("unbalanced braces")


def cpp_fields(path):
    """(offset, type, name, local) of each read statement, in the order of the source."""
    fields, cursor = [], 0
    for line in read_function(path.read_text(encoding="utf-8")).splitlines():
        code = line.split("//", 1)[0]
        for match in READ_STATEMENT.finditer(code):
            type_code = READ_TYPES[match["method"]]
            explicit = match["offset"] is not None or "offset" in match.group(0)
            offset = int(match["offset"] or 0) if explicit else cursor
            fields.append((offset, type_code, match["name"], bool(match["local"])))
            if "stream." in match.group(0):
                cursor += bank_pages.TYPES[type_code][0]
        for match in READ_ARRAY.finditer(code):
            fields.append((cursor, "f4", match["name"], False))
        for match in ADVANCE.finditer(code):
            cursor += int(match["n"])
    return fields


def binding_keys(class_name):
    """Keys of the dict that ``to_dict`` of a class in the bindings returns.

    These are the top-level keys of the first dict literal in ``to_dict`` and the keys it
    assigns afterwards, such as ``data['llik'] = ...``.
    """
    source = BINDINGS_PATH.read_text(encoding="utf-8")
    start = re.search(rf"^cdef class {class_name}\b", source, re.MULTILINE).start()
    end = source.find("\ncdef class ", start + 1)
    body = source[source.index("to_dict(self", start, end) :]
    body = body[: re.search(r"\n    (?:@|c?p?def )", body).start()]
    keys, depth = set(), 0
    for token in re.finditer(r"[{}]|'(\w+)'\s*:", body[body.index("{") :]):
        if token[0] in "{}":
            depth += 1 if token[0] == "{" else -1
            if depth == 0:
                break
        elif depth == 1:
            keys.add(token[1])
    return keys | set(re.findall(r"\[\s*'(\w+)'\s*\]\s*=", body))


def test_banks_exist():
    assert BANKS, f"no banks in {bank_pages.BANKS_DIR}"


@pytest.mark.parametrize("name", sorted(BANKS))
def test_bank_is_documented(name):
    bank = BANKS[name]
    names = [f.name for block in bank.blocks for f in block.fields]
    assert names, "no fields"
    for item in bank.fields:
        assert item.type in bank_pages.TYPES, item.name
        assert item.basis in bank_pages.BASES, item.name
        assert item.meaning.strip() or item.basis == "none" or item.bits, (
            f"{item.name} has no meaning"
        )
    for block in bank.blocks:
        repeated = [
            n for n, k in Counter(f.name for f in block.fields).items() if k > 1
        ]
        assert repeated == [], f"names used twice in {block.name}"


@pytest.mark.parametrize("name", sorted(BANKS))
def test_fields_fill_their_block(name):
    for block in BANKS[name].blocks:
        owners = [0] * block.extent
        for item in block.fields:
            for position in range(
                item.offset, item.offset + (4 if item.optional else item.size)
            ):
                assert position < block.extent, (
                    f"{item.name} runs past the end of {block.name}"
                )
                owners[position] += 1
        holes = [position for position, n in enumerate(owners) if n == 0]
        expected = list(range(block.extent - block.unread_tail, block.extent))
        assert holes == expected, f"bytes of {block.name} that no field holds"
        assert max(owners, default=1) == 1, f"fields of {block.name} overlap"


def test_every_bank_has_one_table():
    tables = Counter()
    evidence = Counter()
    for page in bank_pages.BOOK_DIR.rglob("*.md"):
        text = page.read_text(encoding="utf-8")
        tables.update(m[2] for m in bank_pages.TABLE_MARKER.finditer(text))
        evidence.update(m[2] for m in bank_pages.EVIDENCE_MARKER.finditer(text))
    assert {name: tables[name] for name in BANKS} == dict.fromkeys(BANKS, 1)
    lab = {name for name, bank in BANKS.items() if bank.from_lab}
    assert set(evidence) == lab - {"GAP_WORD"}
    assert max(evidence.values(), default=1) == 1


def test_label_summary_lists_the_lab_banks():
    lists = [
        m[2].split()
        for page in bank_pages.BOOK_DIR.rglob("*.md")
        for m in bank_pages.LABELS_MARKER.finditer(page.read_text(encoding="utf-8"))
    ]
    lab = sorted(name for name, bank in BANKS.items() if bank.from_lab)
    assert [sorted(names) for names in lists] == [lab]


def test_pages_are_up_to_date():
    stale = [
        str(path.relative_to(bank_pages.REPO_DIR))
        for path, content in bank_pages.outputs(BANKS).items()
        if not path.exists() or path.read_text(encoding="utf-8") != content
    ]
    assert stale == [], "run python docs/scripts/bank_pages.py"


def reader_blocks():
    """(bank, reader class, its blocks) for each class that reads blocks of a bank."""
    groups = {}
    for name, bank in BANKS.items():
        for block in bank.blocks:
            reader = block.reader or bank.reader
            if reader:
                groups.setdefault((name, reader), []).append(block)
    return [(name, reader, blocks) for (name, reader), blocks in sorted(groups.items())]


@pytest.mark.parametrize(
    ("name", "reader", "blocks"), reader_blocks(), ids=lambda v: v if isinstance(v, str) else ""
)
def test_python_names_match_the_bindings(name, reader, blocks):
    keys = binding_keys(reader)
    named = {
        re.split(r"[.\[]", key)[0]
        for block in blocks
        for item in block.fields
        for key in item.python or []
    }
    derived = {key for block in blocks for key in block.derived}
    if reader == BANKS[name].reader:
        derived |= set(BANKS[name].derived)
    assert named <= keys, "Python names the bindings do not return"
    assert derived <= keys, "derived keys the bindings do not return"
    assert keys - named - derived <= {"id"}, "keys of the bindings that no field names"


@pytest.mark.parametrize("name", sorted(PARSED_SOURCES))
def test_layout_matches_the_reader(name):
    block = BANKS[name].blocks[0]
    by_offset = {item.offset: item for item in block.fields}
    parsed = cpp_fields(CPP_DIR / PARSED_SOURCES[name])
    assert parsed, "no read statements found"
    for offset, type_code, field_name, local in parsed:
        assert offset in by_offset, (
            f"the reader reads {field_name} at +{offset}, where no field starts"
        )
        item = by_offset[offset]
        assert bank_pages.TYPES[item.type][0] == bank_pages.TYPES[type_code][0], (
            item.name
        )
        if not local:
            assert item.name == field_name, f"+{offset}"
    assert {offset for offset, *_ in parsed} == set(by_offset), (
        "fields the reader does not read"
    )
