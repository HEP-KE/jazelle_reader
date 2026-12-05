---
title: Jazelle Reader
---

jazelle reads the mini-DST files of the SLD experiment at the SLAC Linear Collider. It is a
C++ library with Python bindings that opens the original Jazelle files, gives each bank
family of an event as an array of entries, and converts whole files to Parquet, HDF5,
Feather and JSON. The [README](https://github.com/HEP-KE/jazelle_reader#readme) describes
the installation.

```python
import jazelle

with jazelle.open("events.jazelle") as f:
    event = f[0]
    print(event.ieventh.run, event.ieventh.event)
```

The recorded data of 1996 to 1998 and the simulated events are released on Zenodo
([doi:10.5281/zenodo.19925959](https://doi.org/10.5281/zenodo.19925959)) and described in
the dataset paper, Mach. Learn.: Sci. Technol. 7 (2026) 050602
([doi:10.1088/2632-2153/aea5d7](https://doi.org/10.1088/2632-2153/aea5d7)).

## Contents of the site

- **Using the reader**: reading events, converting files, the command line,
  and the known issues of each version.
- **The mini-DST format**: the records, the order of the bank families, the encoding of
  numbers, the links between banks, and the MC records with their background overlay.
- **Banks**: one page per bank family, with a byte map, the table of its fields and, for
  the banks decoded from the data, the evidence for each field.
- **Decoding**: how those banks were decoded from the data, the checks behind their
  labels, and the questions the files leave open.
- **Development**: building from source, running the tests and adding a bank family.

The help page, linked at the foot of the sidebar, explains the conventions of the field
tables, how to cite the reader and the data, and where to report a problem.
