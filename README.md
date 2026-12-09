# Jazelle Reader

[![PyPI](https://img.shields.io/pypi/v/jazelle.svg)](https://pypi.org/project/jazelle/)
[![Python versions](https://img.shields.io/pypi/pyversions/jazelle.svg)](https://pypi.org/project/jazelle/)
[![Build](https://github.com/HEP-KE/jazelle_reader/actions/workflows/build_and_publish.yml/badge.svg)](https://github.com/HEP-KE/jazelle_reader/actions/workflows/build_and_publish.yml)
[![Documentation](https://img.shields.io/badge/docs-online-blue.svg)](https://alkaidcheng.github.io/jazelle_reader_docs/)
[![License](https://img.shields.io/github/license/HEP-KE/jazelle_reader.svg)](https://github.com/HEP-KE/jazelle_reader/blob/main/LICENSE)

jazelle is a Python package for reading the mini-DST files of the SLD experiment at the
SLAC Linear Collider. It opens the original Jazelle files, gives each bank family of an
event as a sequence of entries or as NumPy and Awkward arrays, and converts whole files to
Parquet, Feather, HDF5 and JSON. Its core is a C++ port of Tony Johnson's
[Java reader](https://github.com/tony-johnson/Jazelle).

```python
import jazelle

with jazelle.open("events.jazelle") as f:
    print(len(f), "events")
    event = f[0]
    print(event.ieventh.run, event.ieventh.event, event.ieventh.evttime)
    for track in event.phchrg:
        print(track.id, track.charge)
    f.save("events.parquet")
```

The [documentation](https://alkaidcheng.github.io/jazelle_reader_docs/) describes the
reader and the file format in full.

## Installation

```bash
pip install jazelle
```

This installs the reader, the `jazelle` command, NumPy 1.20 or later and `tzdata`, which
supplies the time zone rules for the event times on systems without them. That is all that
reading events and NumPy arrays need. jazelle runs on Python 3.9 or later.

### With optional dependencies

The package defines no extras. The Awkward Array output and the file formats each need
packages that are installed by name:

| Output | Packages |
|---|---|
| Awkward Arrays, JSON | `awkward` 2.0 or later |
| Parquet, Feather | `awkward` 2.0 or later, `pyarrow` |
| HDF5 | `h5py` to write, and `awkward` 2.0 or later to read back |

```bash
# For all formats
pip install jazelle awkward pyarrow h5py
```

A conversion stops with an `ImportError` that names the package when it is missing or
older than the version in the table.

### From source

PyPI has wheels for CPython 3.9 to 3.14 on Linux x86-64 (glibc 2.28 or later), macOS on
Apple silicon (macOS 11 or later) and Windows (64-bit and 32-bit). On other platforms, such
as Linux on ARM, Alpine Linux or macOS on Intel, install from source. A source build needs
a C++20 compiler: GCC 10, Clang 11 or MSVC 19.29 (Visual Studio 2019 version 16.10) or
later. pip fetches the other build requirements itself.

```bash
pip install git+https://github.com/HEP-KE/jazelle_reader.git
```

For a development install and the tests, see
[Building and testing](https://alkaidcheng.github.io/jazelle_reader_docs/development/building/).

## Usage

### Reading events

An index reads one event, a slice reads a list of events in parallel, and `iterate()` reads
the file in batches:

```python
with jazelle.open("events.jazelle") as f:
    first_100 = f[:100]
    every_tenth = f[::10]
    for batch in f.iterate(batch_size=1000):
        n_tracks = sum(len(event.phchrg) for event in batch)
```

Each event has its header in `event.ieventh` and one family per bank type, such as
`event.phchrg` for the charged tracks, which behaves like a list of banks.
[Reading events](https://alkaidcheng.github.io/jazelle_reader_docs/guide/reading/) covers
the families and their fields, the event time and the number of threads.

### Arrays

`to_dict()` reads the events into NumPy arrays, one dictionary of fields per family, and
`to_arrays()` returns the same data as an Awkward Array:

```python
import awkward as ak

with jazelle.open("events.jazelle") as f:
    data = f.to_dict()
    arrays = f.to_arrays()

charge = data["PHCHRG"]["charge"]     # every track of every event
offsets = data["PHCHRG"]["_offsets"]  # event i holds tracks offsets[i] to offsets[i + 1]
tracks_per_event = ak.num(arrays["PHCHRG"]["charge"])
```

### Converting files

`save()` chooses the format from the extension of the output file, and so does the
`jazelle convert` command:

```bash
jazelle convert -i events.jazelle -o events.h5
```

[Converting files](https://alkaidcheng.github.io/jazelle_reader_docs/guide/converting/)
describes the formats, the options of each writer and how to read the files back.

### Command line

`jazelle inspect` prints a summary of a file and a table of its events, and `jazelle read`
prints one event:

```bash
jazelle inspect events.jazelle
jazelle read events.jazelle -i 0
```

[Command line](https://alkaidcheng.github.io/jazelle_reader_docs/guide/cli/) lists every option.

### Notebooks

Two notebooks in
[`examples/`](https://github.com/HEP-KE/jazelle_reader/tree/main/examples) show the reader
in use:
[T01](https://github.com/HEP-KE/jazelle_reader/blob/main/examples/T01_quickstart_jazelle.ipynb)
opens a file, reads its events and writes them to other formats, and
[T02](https://github.com/HEP-KE/jazelle_reader/blob/main/examples/T02_Z_Boson_Reconstruction.ipynb)
reconstructs the Z boson peak from lepton pairs with Awkward Array and `vector`.

## Data

The events that SLD recorded from 1996 to 1998, and simulated events, are released on
Zenodo ([doi:10.5281/zenodo.19925959](https://doi.org/10.5281/zenodo.19925959)) as
mini-DSTs and as Parquet files. The dataset paper, Mach. Learn.: Sci. Technol. 7 (2026)
050602 ([doi:10.1088/2632-2153/aea5d7](https://doi.org/10.1088/2632-2153/aea5d7)),
describes the recorded events.
[Known issues](https://alkaidcheng.github.io/jazelle_reader_docs/guide/known-issues/)
lists what jazelle 0.4.0 and earlier read wrongly.

## Bank families and fields

The table lists the fields that the Python interface gives for each bank family. A field
that holds several numbers, such as `hlxpar[6]`, becomes a two-dimensional NumPy array
(N x D) in the output of `to_dict()`, and every bank also has an `id` field (`int32`).

| Bank Family | Field Name | Data Type | Description |
| :--- | :--- | :--- | :--- |
| **IEVENTH** | `run` / `event` | `int32` | SLD Run number and Event number. |
| *(Event Header)* | `evttime` | `int64` | Event time on the SLD online VAX clock, which kept US Pacific local time, as seconds since 1970-01-01 00:00. It is not a Unix timestamp: UTC is 7 h (PDT) or 8 h (PST) later. The `evttime` property of an `IEVENTH` bank gives the UTC time as a datetime. The stored VMS time counts 100 ns intervals from 1858-11-17 00:00, which is 3,506,716,800 s before 1970-01-01 00:00. The original Java reader, and jazelle 0.4.0 and earlier, put that gap 0.73 s longer, so their times are 0.73 s early and their whole seconds one less for about 73% of events, also in the files those versions wrote. |
| | `evttype` | `int32` | Event generation type (0=PHYSICS, 1=TRUTH, 2=FASTMC, etc.). |
| | `trigger` | `int32` | Hardware trigger mask for the readout. |
| | `weight` | `float32` | Event weight (1.0 for real data). |
| | `header` | `int32` | Internal Jazelle pointer to the header bank. |
| **PHBM** | `ecm` / `decm` | `float32` | Center of mass energy (GeV) and its uncertainty. |
| *(Beam Info)* | `pol` / `dpol` | `float32` | Average Compton beam polarization magnitude and error. |
| | `pos` / `dpos` | `float32[3,6]` | Interaction point (X, Y, Z) and symmetric error matrix. |
| **PHPSUM** | `px`, `py`, `pz` | `float32` | Total momentum vector summary. |
| *(Physics Sum)* | `x`, `y`, `z` | `float32` | Geometric event vertex summary. |
| | `charge` | `float32` | Total measured charge. |
| | `status` | `int32` | Reconstruction status flag. |
| | `ptot` | `float64` | Total scalar momentum magnitude. |
| **MCHEAD** | `ntot` | `int32` | Particle count from the generator, usually several times the number of `MCPART` entries in the event. |
| *(MC Header)* | `origin` | `int32` | Origin process bitmask (e.g., Z -> uubar, Z -> mumu). |
| | `ipx`, `ipy`, `ipz` | `float32` | Generated interaction point (X, Y, Z) in cm. |
| **MCPART** | `ptype` | `int32` | Particle code in the JETSET 6.3 numbering (not a PDG code). |
| *(MC Truth)* | `p` / `ptot` / `e` | `float32[3,1,1]`| True (X,Y,Z) momentum, scalar momentum, and total energy. |
| | `charge` | `float32` | True electric charge. |
| | `origin` | `int32` | Simulation history bitmask (decayed, interacted, stopped). |
| | `parent_id` | `int32` | Relational ID pointing to the parent `MCPART` bank. |
| | `xt` | `float32[3]` | True (X,Y,Z) spatial termination or decay coordinate. |
| **PHCHRG** | `hlxpar` | `float32[6]` | Helix parameters: `phi`, `1/pt`, `tan(lambda)`, `x`, `y`, `z`. |
| *(Charged Track)*| `dhlxpar` | `float32[15]` | 5x5 symmetric error matrix for the helix fit. |
| | `bnorm` / `b3norm`| `float32` | 2D and 3D Impact parameters (Distance of closest approach). |
| | `impact` / `impact3`| `float32` | Significance/error of the 2D and 3D impact parameters. |
| | `charge` | `int16` | Reconstructed charge (+1 or -1). |
| | `smwstat` / `status`| `int16`/`int32`| Track swimming status and general reconstruction status. |
| | `tkpar0` | `float32` | Reference point parameter for the track fit. |
| | `tkpar` / `dtkpar` | `float32[5,15]`| Alternative track fit parameters and 5x5 error matrix. |
| | `length` | `float32` | Total reconstructed arc length of the track. |
| | `chi2dt` / `ndfdt` | `float32`/`int16`| Chi-squared and Degrees of Freedom for the tracking fit. |
| | `imc` | `int16` | Pointer/Match to corresponding `MCPART` (for MC). |
| | `nhit` / `nhite` | `int16` | Total tracker hits and Number of expected hits. |
| | `nhitp` / `nmisht` | `int16` | Hits used in the final fit and Number of missing hits. |
| | `nwrght` / `nhitv` | `int16` | Wrong/noise hits and Vertex Detector (VXD) specific hits. |
| | `chi2` / `chi2v` | `float32` | Overall track chi-squared and VXD-specific chi-squared. |
| | `vxdhit` | `int32` | Bitmask indicating which VXD layers were hit. |
| | `mustat` / `estat` | `int16` | Muon (WIC) and Electron (Calorimeter) matching status. |
| | `dedx` | `int32` | Encoded dE/dx (ionization energy loss) for PID. |
| **PHKLUS** | `status` | `int32` | Cluster quality and region status. |
| *(Calo Cluster)* | `eraw` | `float32` | Raw, uncalibrated energy sum of the calorimeter cluster. |
| | `cth` / `wcth` | `float32` | Geometric vs. Energy-weighted cosine(theta) of centroid. |
| | `phi` / `wphi` | `float32` | Geometric vs. Energy-weighted azimuthal angle. |
| | `elayer` | `float32[8]` | Energy deposited at specific depths (EM1, EM2, HAD1, etc.). |
| | `nhit2` / `nhit3` | `int32` | Hit counts isolated to EM and Hadronic sub-clusters. |
| | `cth2` / `wcth2` | `float32` | Geometric vs. Energy-weighted cosine(theta) for EM. |
| | `phi2` / `whphi2` | `float32` | Geometric vs. Energy-weighted phi for EM. |
| | `cth3` / `wcth3` | `float32` | Geometric vs. Energy-weighted cosine(theta) for Hadronic. |
| | `phi3` / `wphi3` | `float32` | Geometric vs. Energy-weighted phi for Hadronic. |
| **PHWIC** | `idstat` | `int16` | Muon identification status and quality flag. |
| *(Muon Iron)* | `nhit` / `nhit45` | `int16` | Total WIC layers hit and specific 45-degree stereo hits. |
| | `npat` / `nhitpat` | `int16` | Distinct patterns found and hits in primary pattern. |
| | `syshit` | `int16` | System bitmask (barrel, endcap, octants). |
| | `qpinit` | `float32` | Initial momentum (q/p) expected as it enters the WIC. |
| | `t1`, `t2`, `t3` | `float32` | Trajectory parameters. |
| | `hitmiss` | `int32` | Bitmask of expected vs. actual layer hits. |
| | `itrlen` | `float32` | Total interaction length (iron amount) penetrated. |
| | `nlayexp` / `nlaybey`| `int16` | Expected layers hit vs. punch-through layers hit. |
| | `missprob` | `float32` | Probability of hadron punch-through misidentified as muon. |
| | `phwicid` | `int32` | WIC internal cluster ID. |
| | `nhitshar` / `nother`| `int16` | WIC hits shared with another track / hits not assigned. |
| | `hitsused` | `int32` | Mask of hits used in the internal WIC track fit. |
| | `pref1` | `float32[3]` | Reference point (X, Y, Z) for the internal WIC track. |
| | `pfit` / `dpfit` | `float32[4,10]`| WIC-only track fit parameters and error matrix. |
| | `chi2` / `ndf` | `float32`/`int16`| Chi-squared and Degrees of Freedom for WIC internal fit. |
| | `punfit` | `int16` | Points deemed unusable and discarded. |
| | `matchChi2`/`matchNdf`| `float32`/`int16`| Chi-squared and NDF of geometric match to CDC track. |
| **PHCRID** | `ctlword` | `int32` | Control word defining successfully read sub-components. |
| *(Cherenkov PID)*| `norm` | `float32` | Normalization factor for the likelihood calculations. |
| | `rc` / `geom` | `int16` | Global reconstruction return code and geometry region. |
| | `trkp` | `int16` | Track momentum bin/flag used during ring resolution. |
| | `nhits` | `int16` | Total Cherenkov photons (Liquid + Gas) for the track. |
| | `liq_*` fields | `int16`/`int32`| `rc`, `nhits`, `besthyp`, `nhexp`, `nhfnd`, `nhbkg`, `mskphot` (Liquid). |
| | `gas_*` fields | `int16`/`int32`| `rc`, `nhits`, `besthyp`, `nhexp`, `nhfnd`, `nhbkg`, `mskphot` (Gas). |
| | `llik_e,mu,pi,k,p` | `float32` | Final combined Log-Likelihoods for PID mass hypotheses. |
| **PHKELID** | `phchrg_id` | `int32` | Relational pointer to the parent `PHCHRG` track. |
| *(Electron PID)* | `idstat` / `prob` | `int16` | Electron ID status and computed probability. |
| | `phi` / `theta` | `float32` | Azimuthal and Polar angles at the calorimeter face. |
| | `qp` | `float32` | Track momentum (q/p). |
| | `dphi`, `dtheta`, `dqp`| `float32` | Error/Spread in angular match and momentum. |
| | `tphi` / `ttheta` | `float32` | Angle of the associated calorimeter cluster centroid. |
| | `isolat` | `float32` | Isolation metric (energy surrounding electron candidate). |
| | `em1` / `em12` | `float32` | Energy in the first EM layer / first two EM layers. |
| | `dem12` | `float32` | Uncertainty on the EM1+2 energy. |
| | `had1` | `float32` | Energy in the first hadronic layer (electron veto). |
| | `emphi` / `emtheta`| `float32` | Width of the EM shower in phi and theta. |
| | `phiwid` / `thewid`| `float32` | Overall transverse width in phi and theta. |
| | `em1x1` | `float32` | Energy in the central 1x1 calorimeter tower. |
| | `em2x2a`, `em2x2b` | `float32` | Energy in the 2x2 tower blocks (configs A & B). |
| | `em3x3a`, `em3x3b` | `float32` | Energy in the 3x3 tower blocks (core vs. extended). |
| **PHKCHRG** | `phchrg_id` | `int32` | Key 1: ID of the linked `PHCHRG` track. |
| *(Cluster Match)*| `phklus_id` | `int32` | Key 2: ID of the linked `PHKLUS` cluster. |
| | `match_probability` | `float32` | Probability of the track-cluster match, 0.01 to 1. |
| | `polar_pull` | `float32` | Polar pull of the track against the cluster's first-layer sub-cluster. |
| | `azimuthal_pull` | `float32` | Azimuthal pull of the track against the cluster's first-layer sub-cluster. |
| **PHPOINT** | `phpsum_id` | `int32` | Master pointer resolving the associated `PHPSUM` bank. |
| *(Master Keys)* | `phchrg_id` | `int32` | Master pointer resolving the associated `PHCHRG` bank. |
| | `phklus_id` | `int32` | Master pointer resolving the associated `PHKLUS` bank. |
| | `phkelid_id` | `int32` | Master pointer resolving the associated `PHKELID` bank. |
| | `phwic_id` | `int32` | Master pointer resolving the associated `PHWIC` bank. |
| | `phcrid_id` | `int32` | Master pointer resolving the associated `PHCRID` bank. |

## Getting help

Report a problem, or ask a question about the format, in the
[GitHub issues](https://github.com/HEP-KE/jazelle_reader/issues).

## Citing

When you use the data, please cite the dataset paper and the Zenodo record above. When you
use the reader, please cite:

```bibtex
@software{jazelle_reader,
  author = {Cheng, Chi Lung},
  title  = {jazelle\_reader: A Modern Python Reader for SLD Jazelle Files},
  year   = {2025},
  url    = {https://github.com/HEP-KE/jazelle_reader}
}
```

## License

MIT, see [LICENSE](https://github.com/HEP-KE/jazelle_reader/blob/main/LICENSE).

## Acknowledgements

Thanks to Tony Johnson for the Java reader that jazelle is based on, to the SLD
Collaboration for the Jazelle format and the data, and to SLAC National Accelerator
Laboratory for the SLD experiment and its support of data preservation.
