---
title: Adding a bank family
summary: Every file to change when the reader learns a new bank family, from the C++ bank type to the Python package.
---

Every file to change when the reader learns a new bank family, in the order the build
needs them. The examples use the placeholder `XYZAB`; MCPART and MCPNT are the existing
banks to copy from.

A "bank family" is a homogeneous collection of records (one per
`MCPNT`, one per `MCPART`, etc.) parsed out of the MINIDST data
buffer. Each family corresponds to one Fortran-era bank template and
one entry in the PHMTOC table of contents.

## Checklist

For a new bank `XYZAB`:

1. [C++ bank type]      Create `include/jazelle/banks/XYZAB.hpp` and
                        `src/banks/XYZAB.cpp`
2. [C++ build]          Add `src/banks/XYZAB.cpp` to `CMakeLists.txt`
3. [C++ registration]   Add to `include/jazelle/AllBanks.hpp`
4. [C++ registration]   Add to `include/jazelle/BankTraits.hpp`
5. [C++ registration]   Add to the `BankTypes` list in
                        `include/jazelle/JazelleEvent.hpp`
6. [C++ registration]   Add to `kKnownFamilies` in
                        `src/JazelleFile.cpp`
7. [C++ parser]         Add the read loop to `parseMiniDst` in
                        `src/JazelleFile.cpp` (plus parent/pointer
                        resolution if applicable)
8. [Python bindings]    Add the `cppclass` block to
                        `bindings/jazelle_cython.pxd`
9. [Python bindings]    Add the `cdef class` wrapper in
                        `bindings/jazelle_cython.pyx`
10. [Python bindings]   Add the family accessor property to the
                        `JazelleEvent` class in `jazelle_cython.pyx`
11. [Python bindings]   Register the bank's extractor in
                        `_init_extractors()` in `jazelle_cython.pyx`
12. [Python package]    Re-export from `python/jazelle/__init__.py`

The order matters: steps 8 to 10 fail to compile until steps 1 to 6 are
in place, and step 7 won't actually populate the family until step 5 makes
it discoverable to the event.

## 1. The bank type

### `include/jazelle/banks/XYZAB.hpp`

```cpp
#pragma once

#include "../Bank.hpp"
#include <cstdint>

namespace jazelle
{
    class DataBuffer;
    class JazelleEvent;

    /**
     * @struct XYZAB
     * @brief One-line description of what this bank represents.
     */
    struct XYZAB : public Bank
    {
        // Bit-flag definitions, if the template defines any:
        struct SomeBitField {
            static constexpr int32_t FOO = (1 << 0);
            static constexpr int32_t BAR = (1 << 1);
        };

        // Plain-old-data members (one per template field). Prefer
        // scalar floats over std::array<float, N> so the Cython
        // bindings can expose each as a flat property (see MCPART for
        // the rationale).
        float    px, py, pz;
        int32_t  some_int;
        // ... etc.

        // Pointers to related banks resolved after the family is built
        // (see JazelleFile.cpp's resolution loop):
        int32_t  parent_id;
        XYZAB*   parent = nullptr;

        explicit XYZAB(int32_t id) : Bank(id) {}

        int32_t read(const DataBuffer& buffer, int32_t offset,
                     JazelleEvent& event) override;
    };
} // namespace jazelle
```

### `src/banks/XYZAB.cpp`

```cpp
#include "jazelle/banks/XYZAB.hpp"
#include "DataBuffer.hpp"

namespace jazelle
{
    int32_t XYZAB::read(const DataBuffer& buffer, int32_t offset,
                        JazelleEvent& /*event*/)
    {
        int32_t o = offset;

        px       = buffer.readFloat(o);  o += 4;
        py       = buffer.readFloat(o);  o += 4;
        pz       = buffer.readFloat(o);  o += 4;
        some_int = buffer.readInt(o);    o += 4;
        // ... etc.

        return o - offset;   // total bytes consumed
    }
} // namespace jazelle
```

**Conventions:**

- Return the number of bytes consumed. The caller (`parseMiniDst`)
  uses this to advance its `offset` cursor.
- If the bank has a variable-length encoding (e.g. PHPOINT-style
  mask-driven pointers, or MCPART's optional E field), the read
  function chooses the size dynamically and returns the actual count.
- Keep the bank's POD members public; the Cython bindings read them
  directly without an accessor layer.
- `m_id` (the bank ID) is inherited from `Bank` and can be set by
  the caller via `add(id)`, or written directly inside `read()` if
  the ID is packed into the body. See MCPART for an example of the
  latter.

## 2. CMakeLists.txt

The bank source file must be added to the build. `CMakeLists.txt` lists
the sources of the core library explicitly, so a missing file fails the
build at once. Add yours in alphabetical order:

```cmake
add_library(jazelle_reader_core STATIC
    src/JazelleFile.cpp
    src/JazelleStream.cpp
    src/PHMTOC.cpp
    src/banks/CRIDHYP.cpp
    src/banks/IEVENTH.cpp
    # ...
    src/banks/XYZAB.cpp     # <-- add here
    # ...
)
```

A clean rebuild (`rm -rf build/ && cmake -B build && cmake --build
build`) is recommended after CMake list changes; some generators don't
pick up new sources on incremental builds.

## 3. AllBanks.hpp

Add `#include "banks/XYZAB.hpp"` next to the other bank includes.
This lets downstream code pull in every bank type with a single
include.

## 4. BankTraits.hpp

Add the bank-name specialization:

```cpp
template<> inline constexpr std::string_view bank_name<XYZAB> = "XYZAB";
```

This is used by `Family::name()`, `to_dict`, table display, etc. The
string must match how the bank is referred to in the TOC documentation
and in user-facing output.

## 5. JazelleEvent.hpp

Add `XYZAB` to the `BankTypes` tuple. The tuple defines which families
an event holds and is the source of truth for
`event.get<XYZAB>()`.

## 6. kKnownFamilies in JazelleFile.cpp

`kKnownFamilies` is the set of family names that
`JazelleFile::getBankFamilyOffset(name)` accepts:

```cpp
static const std::set<std::string> kKnownFamilies = {
    "MCHEAD", "MCPART", "MCPNT", "PHPSUM", "PHCHRG", "PHKLUS", "PHWIC",
    // ...
    "XYZAB",     // <-- add here
};
```

Without this step parsing still works, and the family still appears in
`getWalkReport()` and `getBankFamilyOffsets()`, which come from the walk
in `parseMiniDst`, but `getBankFamilyOffset("XYZAB")` raises an
"Unknown bank family" error.

## 7. parseMiniDst in JazelleFile.cpp

In `parseMiniDst`, between the families that come before and after
XYZAB in the binary stream, add the read loop. The minimal form:

```cpp
RECORD_FAMILY_OFFSET("XYZAB", toc.m_nXyzab);   // records the extent in the walk report
auto& xyzabFam = event.get<XYZAB>();
xyzabFam.reserve(toc.m_nXyzab);   // count comes from PHMTOC

for (int32_t i = 0; i < toc.m_nXyzab; i++) {
    // If the bank ID is the first 2 or 4 bytes of the row, peek it:
    const int32_t bank_id = buffer.readShort(offset);  // or readInt(offset+N)
    XYZAB* b = xyzabFam.add(bank_id);
    offset += b->read(buffer, offset, event);
}
```

**Variations:**

- **ID packed inside the body**: peek the ID-word at the byte offset
  where it lives. MCPART does this at `offset + 12`.
- **Variable-length**: call `read()`, which returns the actual
  size. The cursor advances correctly even when rows differ.
- **Multi-pass banks** (two-keyed, like MCPNT): write each pass in
  sequence. Pass 2 typically just fills in pointer fields on banks
  already created in Pass 1.

After all bank families are read, resolve cross-family pointers in
a separate loop:

```cpp
for (size_t i = 0; i < xyzabFam.size(); ++i) {
    XYZAB* b = xyzabFam.at(i);
    b->parent = (b->parent_id > 0)
                ? xyzabFam.find(b->parent_id)
                : nullptr;
}
```

## 8. Cython declaration in `bindings/jazelle_cython.pxd`

Add the C++ class declaration:

```cython
cdef extern from "jazelle/banks/XYZAB.hpp" namespace "jazelle":
    cdef cppclass CppXYZAB "jazelle::XYZAB"(CppBank):
        CppXYZAB(int32_t)
        float px, py, pz
        int32_t some_int, parent_id
```

Only declare the members Python needs to read; methods and helpers
can be omitted.

## 9. Cython wrapper in `bindings/jazelle_cython.pyx`

Add a `cdef class XYZAB(Bank)` with:

- `__init__` that refuses direct instantiation
- `__repr__`
- One `@property` per scalar field
- A `cpdef dict to_dict(self)` returning a flat dict
- A `@staticmethod def bulk_extract(Family family)` returning a dict
  of 1-D numpy arrays
- A `@staticmethod cdef dict extract_from_vector(...)` used by the
  parallel batch path

Use the **MCPART** wrapper as the template: it is the most complete
example and covers all the patterns. Do **not** expose 3-vector arrays
(`p`, `xt`); break them into scalar properties (`px, py, pz`,
`xt_x, xt_y, xt_z`) for consistency with PHPSUM.

## 10. JazelleEvent family accessor (same `.pyx` file)

For each bank family there's a snake-case `@property` on `JazelleEvent`
that returns the wrapped family directly, so users can write
`event.xyzab` instead of `event.getFamily("XYZAB")`. Find the cluster
of existing accessors near the top of the class (look for
`def mcpart(self):`) and add yours in binary-stream order:

```cython
cdef class JazelleEvent:
    # ... existing fields ...

    @property
    def mcpart(self):
        return wrap_family(&self.cpp_event.get[pxd.CppMCPART](),
                           self, MCPART)

    @property
    def xyzab(self):                                           # <-- add
        return wrap_family(&self.cpp_event.get[pxd.CppXYZAB](),
                           self, XYZAB)

    # ... other existing accessors ...
```

The property's name should be lowercase (`xyzab`, `mcpnt`, `phwmc`)
to match Python convention; the C++ template argument (`CppXYZAB`)
and the Python wrapper class (`XYZAB`) keep their canonical casing.

Without this step `event.getFamily("XYZAB")` still works, since that
path goes through `_WRAPPER_MAP` and needs only steps 1 to 9. What you lose is the convenient attribute-style access and IDE
autocomplete.

## 11. Register the extractor in `_init_extractors()` (same `.pyx` file)

`_init_extractors()` is the single source of truth for which banks
participate in the parallel batch extraction path. It maps a bank
name to its `extract_from_vector` static method. Without registration,
`bulk_extract` for that bank works via the per-family path but the
batch / parallel path silently skips it.

Find `_init_extractors` near the bottom of the file and add the
registration:

```cython
cdef void _init_extractors():
    """
    Populate the C++ function pointer map.
    This runs once when the module is imported.
    """
    register_extractor(b"IEVENTH", IEVENTH.extract_from_vector)
    register_extractor(b"MCHEAD",  MCHEAD.extract_from_vector)
    register_extractor(b"MCPART",  MCPART.extract_from_vector)
    # ...
    register_extractor(b"XYZAB",   XYZAB.extract_from_vector)   # <-- add
    # ...
```

The byte-string name (`b"XYZAB"`) must match the canonical bank name
used everywhere else: in `BankTraits.hpp`, in `kKnownFamilies` and as
the `_WRAPPER_MAP` key. If the strings don't
match, the batch path silently returns nothing for that family.

## 12. Python package, `python/jazelle/__init__.py`

The Python wrapper class needs to be re-exported from the package's
top-level namespace so users can write `from jazelle import XYZAB` (or
`jazelle.XYZAB`). Add it to the import that pulls the bank classes from
the compiled extension:

```python
from .jazelle_cython import (
    PIDVEC, CRIDHYP,
    IEVENTH, MCHEAD, MCPART, MCPNT, PHPSUM, PHCHRG,
    # ...
    XYZAB,                # <-- add here
)
```

Add `'XYZAB'` to the bank names in `__all__` as well, so that
`from jazelle import *` includes it:

```python
__all__ = [
    # ...
    # Banks
    'IEVENTH', 'MCHEAD', 'MCPART', 'MCPNT', 'PHPSUM', 'PHCHRG',
    # ...
    'XYZAB',
]
```

Without this step the bank is still parsed and reachable through
`event.getFamily("XYZAB")`, but `from jazelle import XYZAB` raises
ImportError and IDE autocomplete does not find it.

## Rebuild

```bash
# Clean build is safest after CMake/typelist changes:
rm -rf build/
cmake -B build
cmake --build build

# Rebuild the .so the python package imports:
pip install -e .
```

Common failure modes after partial rebuilds:

- **Stale `.o` files.** Symptoms include "duplicate bank id" runtime
  errors that don't match the new logic, or family sizes off by one.
  Fix: `rm -rf build/` and rebuild from scratch.
- **Cython `.so` not rebuilt.** Symptoms include ImportError or the
  new bank class not appearing in the module. Fix: re-run
  `pip install -e .`.
- **Bank parses but `event.xyzab` raises AttributeError.** Step 10
  (JazelleEvent property) was skipped. The bank is in the event's
  family tuple but lacks the named accessor. Use
  `event.getFamily("XYZAB")` as a workaround until the property is
  added.
- **Bank parses but batch extraction returns nothing for it.**
  Step 11 (`_init_extractors` registration) was skipped. Per-event
  `family.bulk_extract()` still works; the parallel batch path
  doesn't.

## Sanity checks

After the rebuild, run on a known-good file:

1. **TOC counts match family sizes**:
   `assert len(event.getFamily("XYZAB")) == toc.n_xyzab`
2. **Family is in the known-families registry**:
   `assert "XYZAB" in file.getBankFamilyOffsets()`
3. **`offset` reaches the next family cleanly**: the loop for the
   *next* bank after XYZAB must not crash with "duplicate id" or
   out-of-range pointer errors, which are the signatures of misalignment.
4. **Cross-family pointers resolve**: spot-check a few `parent_id`s
   against the resolved `parent` pointer's id.
5. **Python access works**: `to_dict()`, `bulk_extract()`, and
   `__repr__` on a sample bank all run without exceptions.
6. **Top-level import works**:
   `python -c "from jazelle import XYZAB; print(XYZAB)"`
7. **Attribute-style family access works**:
   `event.xyzab` returns a Family object (not an AttributeError).
8. **Batch extraction includes the bank**: when running the parallel
   batch path on a sample with `n_xyzab > 0`, the resulting dict
   contains an `'XYZAB'` key with non-empty arrays.