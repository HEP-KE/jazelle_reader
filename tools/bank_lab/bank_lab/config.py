"""Central defaults for the bank-decoding lab.

The data locations, the format constants the lab relies on, the sample sizes
and the thresholds of its checks live here. Override the locations by
constructing :class:`LabConfig` with keyword arguments or through the command
line options of each module.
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
    holdout_dir : Path
        Directory holding whole files reserved for the final check of a spec.
    census_dir : Path
        Output directory for per-file census tables.
    sample_dir : Path
        Directory of the working and holdout samples.
    """

    data_dirs: tuple[Path, ...] = field(default_factory=lambda: (
        DATA_ROOT_DIR / "minidst_raw",
    ))
    holdout_dir: Path = DATA_ROOT_DIR / "holdout"
    census_dir: Path = DATA_ROOT_DIR / "census"
    sample_dir: Path = DATA_ROOT_DIR / "lab" / "samples"


def config_with(data_dirs: tuple[Path, ...] | None = None, holdout_dir: Path | None = None,
                census_dir: Path | None = None, sample_dir: Path | None = None) -> LabConfig:
    """Return the default :class:`LabConfig` with the given fields replaced.

    Fields passed as ``None`` keep their default, so command line options that
    were not given can be passed through unchanged.
    """
    config = LabConfig()
    return replace(
        config,
        data_dirs=config.data_dirs if data_dirs is None else data_dirs,
        holdout_dir=config.holdout_dir if holdout_dir is None else holdout_dir,
        census_dir=config.census_dir if census_dir is None else census_dir,
        sample_dir=config.sample_dir if sample_dir is None else sample_dir,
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

OTHER_BLOCK_SIZES = {"PHKCHRG_PASS1": 16, "PHKCHRG_PASS2": 4, "PHWMC_HEADER": 20, "PHWMC_PAIR": 8}
"""Blocks before the tail and their entry sizes (src/JazelleFile.cpp, src/banks/PHWMC.cpp)."""

PHBM_ANCHOR_OFFSETS = {"ecm": 0, "decm": 4, "pos_x": 8, "pos_y": 12, "pos_z": 16, "pol": 44,
                       "dpol": 48}
"""Validated PHBM anchor fields and their byte offsets (src/banks/PHBM.cpp)."""

# --- File names ---------------------------------------------------------------

MC_FILE_MARKER = "mc74"
"""Part of every MC file name, e.g. ``qf1569.qf1569.5ne-mc74_96r18_mdst.7b1.jazelle``
(Zenodo record 22732257, ``sld_minidsts_jazelle_MC.zip``)."""

DATA_FILE_MARKER = "rec9"
"""Part of every data file name, e.g. ``qf1065.qf1065.5nrec97v18_mdst_1.7b1.jazelle``
(Zenodo record 22732257, ``sld_minidsts_jazelle_1996_1998.zip``)."""

# --- Spec vocabulary ----------------------------------------------------------

FIELD_LABELS = ("confirmed", "plausible", "unknown")
"""Labels a spec field may carry, strongest first. The Specs section of the lab
README states what each one requires."""

RECORD_KINDS = ("data", "mc")
"""Record kinds a spec's ``kinds`` may name, as :func:`bank_lab.census.file_kind`
classifies the raw files by :data:`DATA_FILE_MARKER` and :data:`MC_FILE_MARKER`."""

# --- Sampling ---------------------------------------------------------------

RECORDS_PER_DATA_FILE = 300
"""Working sample: records per data file (65 files -> about 19.5k records)."""

RECORDS_PER_MC_FILE = 1500
"""Working sample: records per MC file (8 files -> 12k records; MC-only banks need more)."""

HOLDOUT_RECORDS_PER_DATA_FILE = 1000
HOLDOUT_RECORDS_PER_MC_FILE = 3000
"""Holdout sample sizes (3 data files, 1 MC file)."""

# --- Check thresholds ---------------------------------------------------------

DEFAULT_MIN_PASS = 0.999
"""Share of entries an exact expectation must satisfy when its spec sets no
``min_pass``. A lab choice: it allows about one bad entry in a thousand."""

DEFAULT_MIN_ABS_R = 0.5
"""Smallest Pearson ``|r|`` a correlation expectation needs when its spec sets no
``min_abs_r``. A lab choice."""

NULL_RATIO = 5.0
"""A correlation must exceed this multiple of its ``|r|`` after shuffling one side
across entries. A lab choice."""

SHUFFLE_SEED = 20261117
"""Seed of the shuffled pairing, fixed so that reports are reproducible."""

THRUST_SEEDS = 4
"""Thrust search: start axes taken from the hardest particles of the event."""

THRUST_ITERATIONS = 20
"""Thrust search: iterations from each start axis."""

MIN_FRACTION_FOR_LABEL = 0.99
"""Share of entries a word must show to be profiled as ASCII, VAX float or small
integer. A lab choice."""
