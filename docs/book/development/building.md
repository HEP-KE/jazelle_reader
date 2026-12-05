---
title: Building and testing
summary: "A development install from a clone, the C++ unit tests, the Python tests with `JAZELLE_TEST_FILE`, and the benchmark scripts."
---

This page sets up a development install from a clone of the repository and runs the two
test suites: the C++ unit tests and the Python tests, which read a mini-DST file that the
repository does not contain.

## Requirements

| Requirement | Needed for |
|---|---|
| A C++20 compiler: GCC 10 or later, Clang 11 or later, or MSVC 19.29 or later | everything |
| Python 3.9 or later with pip | everything |
| CMake 3.15 or later | the C++ tests (pip fetches CMake for the package build when none is installed) |
| GoogleTest | the C++ tests |
| `pytest`, `awkward`, `pyarrow`, `h5py` | the Python tests |
| A mini-DST file | the Python tests |

GoogleTest comes from the usual package managers, for instance as `libgtest-dev` on Debian
and Ubuntu, `googletest` in Homebrew or `gtest` on conda-forge.

## Development install {: #editable }

```bash
git clone https://github.com/HEP-KE/jazelle_reader.git
cd jazelle_reader
pip install -e .
```

pip builds the package with scikit-build-core, which runs CMake: CMake compiles the C++
core in `src/` into a static library, translates the bindings
`bindings/jazelle_cython.pyx` to C++ with Cython, and links them into the extension module
`jazelle_cython` of the package `jazelle`. CMake uses the system's default C++ compiler.
To choose another, set `CXX` for the command, as in `CXX=clang++ pip install -e .`.

The editable install uses the Python sources in `python/jazelle/` where they are, so a
change there takes effect at the next import. A change to the C++ sources in `include/`
and `src/` or to the bindings in `bindings/` takes effect only after `pip install -e .`
runs again.

| Directory | Holds |
|---|---|
| `include/jazelle/` | C++ headers of the file, event, family and bank classes |
| `src/` | C++ sources: record and stream reading, and one file per bank in `src/banks/` |
| `bindings/` | Cython bindings of `JazelleFile`, `JazelleEvent`, `Family` and the banks |
| `python/jazelle/` | Python package: `jazelle.open()`, the display, the converters, the writers and the command line |
| `tests/cpp/`, `tests/python/` | the tests |
| `benchmarks/` | the benchmark scripts |

## C++ tests

The C++ tests are off by default and are turned on with `BUILD_TESTS`:

```bash
cmake -S . -B build -DBUILD_TESTS=ON
cmake --build build --target jazelle_cpp_tests
ctest --test-dir build --output-on-failure
```

They check the binary helpers in `src/utils/BinaryIO.hpp`: the conversion of VAX F
floating-point numbers and the little-endian reads. The configure step looks for Python and
NumPy as well, because the same `CMakeLists.txt` defines the extension module, but building
only the target `jazelle_cpp_tests` needs no Cython. If CMake does not find GoogleTest,
pass its installation prefix with `-DCMAKE_PREFIX_PATH=<prefix>`. `ctest --test-dir` needs
CMake 3.20 or later; with an older CMake, run `ctest --output-on-failure` inside `build`.

## Python tests {: #python-tests }

The Python tests run against the installed package, so make the
[development install](#editable) first, then add the packages the tests import:

```bash
pip install pytest awkward pyarrow h5py
```

The tests read a mini-DST file named by the environment variable `JAZELLE_TEST_FILE`:

=== "Linux and macOS"

    ```bash
    export JAZELLE_TEST_FILE=/data/sld/qf1065.qf1065.5nrec97v18_mdst_1.7b1.jazelle
    pytest tests/python
    ```

=== "Windows"

    ```powershell
    $env:JAZELLE_TEST_FILE = "D:\data\sld\qf1065.qf1065.5nrec97v18_mdst_1.7b1.jazelle"
    pytest tests/python
    ```

`tests/python/conftest.py` reads the variable in the fixture `jazelle_data_path`. When it
is not set, or names a file that does not exist, every test that needs a file is skipped,
and only the display tests that build their own tables run. Any mini-DST file serves: the
tests read its first events, compare sequential and parallel reading, walk the record
layout, run the command line and convert a few events to Parquet, HDF5 and JSON in a
temporary directory. `tests/python/test_streamers.py` imports `awkward` when it is collected, so
without `awkward` the run stops with a collection error rather than a skip.

## Benchmarks {: #benchmarks }

The scripts in `benchmarks/` time the reader on a file given as their first argument and
print the throughput of each case:

| Script | Measures |
|---|---|
| `bench_batching.py` | `to_arrays()` at batch sizes from 1 to 50000 |
| `bench_threading.py` | `to_arrays()` with 1, 2, 4 and more threads up to the number of cores, at batch size 1000 |
| `bench_formats.py` | sequential and batched iteration, `to_dict()`, `to_arrays()` and writing each of the four formats |

| Option | Default | Meaning |
|---|---|---|
| `-n N`, `--count N` | -1 | Number of events; -1 takes the whole file. |
| `-r N`, `--runs N` | 5 | Number of timed runs of each case. |
| `-o PATH`, `--output PATH` | none | JSON file for the results. |
| `-t N`, `--threads N` | 0 | Threads, in `bench_batching.py` only; 0 is one per core. |

```bash
python benchmarks/bench_threading.py events.jazelle -n 5000 -r 3
```

[Converting files](../guide/converting.md#speed) summarises what the benchmarks show.
