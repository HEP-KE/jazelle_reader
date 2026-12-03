"""Tests of the census helpers."""

from pathlib import Path

import pytest
from bank_lab.census import file_kind


@pytest.mark.parametrize(("name", "kind"), [
    ("qf1569.qf1569.5ne-mc74_96r18_mdst.7b1.jazelle", "mc"),
    ("qf1065.qf1065.5nrec97v18_mdst_1.7b1.jazelle", "data"),
    ("qf2144.mcwab_96r14", "other"),
])
def test_file_kind_from_name(name, kind):
    assert file_kind(Path(name)) == kind
