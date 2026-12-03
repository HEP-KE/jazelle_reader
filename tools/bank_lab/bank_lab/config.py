"""Central defaults for the bank-decoding lab.

The data locations and the format constants the lab relies on live here.
Override the locations by constructing :class:`LabConfig` with keyword
arguments or through the command line options of each module.
"""

from __future__ import annotations

from dataclasses import dataclass, field, replace
from pathlib import Path

# --- Locations ----------------------------------------------------------------

DATA_ROOT_DIR = Path.home() / "data" / "sld"
"""Root of the local data area, outside any repository. The raw files are copies
of NERSC ``minidst_raw`` (via Globus) and are also archived on Zenodo."""


@dataclass(frozen=True)
class LabConfig:
    """Locations shared by the lab modules.

    Parameters
    ----------
    data_dirs : tuple of Path
        Directories holding the raw mini-DST files used for decoding work.
    census_dir : Path
        Output directory for per-file census tables.
    """

    data_dirs: tuple[Path, ...] = field(default_factory=lambda: (
        DATA_ROOT_DIR / "minidst_raw",
    ))
    census_dir: Path = DATA_ROOT_DIR / "census"


def config_with(data_dirs: tuple[Path, ...] | None = None,
                census_dir: Path | None = None) -> LabConfig:
    """Return the default :class:`LabConfig` with the given fields replaced.

    Fields passed as ``None`` keep their default, so command line options that
    were not given can be passed through unchanged.
    """
    config = LabConfig()
    return replace(
        config,
        data_dirs=config.data_dirs if data_dirs is None else data_dirs,
        census_dir=config.census_dir if census_dir is None else census_dir,
    )


# --- Format constants -------------------------------------------------------

TOC_COUNT_FIELDS: tuple[str, ...] = (
    "n_mcpart", "n_phpsum", "n_phchrg", "n_phklus", "n_phktrk", "n_phwic",
    "n_phwmc", "n_phcrid", "n_phpoint", "n_mcpnt", "n_phkmc1", "n_phkchrg",
    "n_phbm", "n_phevcl", "n_mcbeam", "n_phkelid", "n_phvxov",
)
"""PHMTOC count fields in on-disk order (src/PHMTOC.cpp, PHMTOC::PHMTOC), named as the
properties of ``JazelleFile.toc``."""

RECORD_HEADER_FIELDS: tuple[str, ...] = (
    "recno", "recordType", "format", "tocrec", "datrec", "tocsiz", "datsiz",
    "tocoff1", "datoff", "usrnam", "usroff", "lrecflgs",
)
"""Logical record header fields kept in the census
(JazelleFile.getRecordHeader(); include/jazelle/JazelleFile.hpp, RecordHeader)."""

TAIL_SIZES = {
    "PHKMC1_PASS1": 20,   # per bank: packed ids, E, X(3); two-key relation table
    "PHKMC1_PASS2": 4,    # per bank: (own id << 16) | PHKLUS id
    "PHBM": 60,           # src/banks/PHBM.cpp
    "PHEVCL": 72,         # census: data tail without PHVXOV is 72 + 4 bytes
    "MCBEAM": 76,         # "XBEAM   " found 72 bytes after PHEVCL starts
    "GAP_WORD": 4,        # 4-byte word between PHEVCL/MCBEAM and PHVXOV
    "PHVXOV_HEADER": 16,  # [id, n_hits, link, n_hits]
    "PHVXOV_HIT": 80,     # per hit
}
"""Byte sizes of the blocks after PHKCHRG, in stream order, under the structural
hypothesis that ``bank_lab.tail`` checks on every record."""

MCBEAM_SIGNATURE = b"XBEAM   "
"""First 8 bytes of every MCBEAM entry, checked by ``bank_lab.tail`` on every MC record."""

# --- File names ---------------------------------------------------------------

MC_FILE_MARKER = "mc74"
"""Part of every MC file name, e.g. ``qf1569.qf1569.5ne-mc74_96r18_mdst.7b1.jazelle``
(Zenodo record 22732257, ``sld_minidsts_jazelle_MC.zip``)."""

DATA_FILE_MARKER = "rec9"
"""Part of every data file name, e.g. ``qf1065.qf1065.5nrec97v18_mdst_1.7b1.jazelle``
(Zenodo record 22732257, ``sld_minidsts_jazelle_1996_1998.zip``)."""
