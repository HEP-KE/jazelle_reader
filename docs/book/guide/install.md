---
title: Installing
summary: Installing jazelle from PyPI or from source, the packages each output format needs, and the supported Python versions and platforms.
---

jazelle is installed with pip. This page covers the prebuilt wheels, the packages that the
conversions need, and building the package from source where no wheel exists.

## Install from PyPI

```bash
pip install jazelle
```

This installs the reader, the `jazelle` command and NumPy, the one declared dependency.
It is all that reading events and [NumPy arrays](reading.md#numpy) need.

jazelle 0.4.0 also imports `packaging` without declaring it, so pip does not install it.
Most environments already have it. If `import jazelle` stops with
`No module named 'packaging'`, install it alongside:

```bash
pip install jazelle packaging
```

Check the installation with

```bash
python -c "import jazelle; print(jazelle.__version__)"
```

## Packages for arrays and conversion {: #optional-packages }

The package defines no extras, so `pip install jazelle[...]` installs nothing more. The
Awkward Array output and the file formats each need packages that are installed by name:

| Feature | Packages |
|---|---|
| Awkward Arrays (`to_arrays()`) | `awkward` 2.0 or later |
| JSON | `awkward` |
| Parquet and Feather | `awkward`, `pyarrow` |
| HDF5 | `h5py`, `awkward` |

The HDF5 writer takes the NumPy columns, but it imports `awkward` as well, and reading an
HDF5 file back returns an Awkward Array. To install everything:

```bash
pip install jazelle awkward pyarrow h5py
```

A conversion that lacks a package stops with an `ImportError` that names it.

## Python versions and platforms {: #platforms }

jazelle supports CPython 3.8 to 3.14. PyPI holds a wheel for each of these versions on the
following platforms:

| Platform | Wheels |
|---|---|
| Linux | x86-64 with glibc 2.28 or later (manylinux_2_28) |
| macOS | Apple silicon, macOS 11 or later |
| Windows | 64-bit and 32-bit |

No wheel exists for other platforms, such as Linux on ARM, Linux with musl libc (Alpine)
or macOS on Intel processors, and no source distribution is published either, so pip finds
nothing to install there. On those platforms, install from source.

## Install from source {: #from-source }

A source build compiles the C++ core and the Cython bindings. It needs a C++20 compiler:
GCC 10 or later, Clang 11 or later, or MSVC 19.29 or later (Visual Studio 2019 version
16.10). On macOS the Xcode Command Line Tools provide Clang. pip fetches the other build
requirements (scikit-build-core, Cython 3 and NumPy) by itself, and CMake 3.15 or later as
well when none is installed.

Install the latest code from GitHub with

```bash
pip install git+https://github.com/HEP-KE/jazelle_reader.git
```

or from a clone:

```bash
git clone https://github.com/HEP-KE/jazelle_reader.git
```

```bash
pip install ./jazelle_reader
```

To work on the code itself, use an editable install as described in
[Building and testing](../development/building.md).
