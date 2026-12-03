"""Tests for the version key and the optional-dependency check in jazelle.utils."""

import importlib.machinery
import random
import sys
import types

import pytest
from jazelle.utils import requires_packages, version_key

FAKE_PACKAGE = "jazelle_test_fake_package"
MISSING_PACKAGE = "jazelle_test_missing_package"

# The ordering example of PEP 440, in ascending order:
# https://peps.python.org/pep-0440/#summary-of-permitted-suffixes-and-relative-ordering
PEP440_ORDERED_VERSIONS = [
    "1.dev0",
    "1.0.dev456",
    "1.0a1",
    "1.0a2.dev456",
    "1.0a12.dev456",
    "1.0a12",
    "1.0b1.dev456",
    "1.0b2",
    "1.0b2.post345.dev456",
    "1.0b2.post345",
    "1.0rc1.dev456",
    "1.0rc1",
    "1.0",
    "1.0+abc.5",
    "1.0+abc.7",
    "1.0+5",
    "1.0.post456.dev34",
    "1.0.post456",
    "1.0.15",
    "1.1.dev1",
]


def test_version_key_follows_pep440_example():
    keys = [version_key(text) for text in PEP440_ORDERED_VERSIONS]
    for i in range(len(keys) - 1):
        assert keys[i] < keys[i + 1], PEP440_ORDERED_VERSIONS[i : i + 2]

    shuffled = PEP440_ORDERED_VERSIONS[:]
    random.Random(0).shuffle(shuffled)
    assert sorted(shuffled, key=version_key) == PEP440_ORDERED_VERSIONS


@pytest.mark.parametrize(
    "lower, higher",
    [
        ("1.9", "1.10"),
        ("1.10.3", "2.0.0"),
        ("2.0.0rc1", "2.0.0"),
        ("2.0.0", "1!0.1"),
        ("0", "0.0.1"),
        ("1.0+abc", "1.0+abc.1"),
    ],
)
def test_version_key_orders_pair(lower, higher):
    assert version_key(lower) < version_key(higher)


@pytest.mark.parametrize(
    "spelling, normal_form",
    [
        ("2.0", "2.0.0"),
        ("v1.0", "1.0"),
        ("0!1.0", "1.0"),
        (" 1.0\n", "1.0"),
        ("1.0alpha1", "1.0a1"),
        ("1.0-a.1", "1.0a1"),
        ("1.0RC1", "1.0rc1"),
        ("1.0c1", "1.0rc1"),
        ("1.0preview1", "1.0rc1"),
        ("1.0-1", "1.0.post1"),
        ("1.0rev2", "1.0.post2"),
        ("1.0.post", "1.0.post0"),
        ("1.0.dev", "1.0.dev0"),
        ("1.0+ABC-5", "1.0+abc.5"),
    ],
)
def test_version_key_equates_alternative_spelling(spelling, normal_form):
    assert version_key(spelling) == version_key(normal_form)


@pytest.mark.parametrize("text", ["", "not-a-version", "1..0", "1.0-", "1.0+", "1.0.0.x"])
def test_version_key_rejects_invalid_version(text):
    with pytest.raises(ValueError, match="Invalid PEP 440 version"):
        version_key(text)


@pytest.fixture
def fake_package(monkeypatch):
    """An importable stand-in package without a version; tests set ``__version__``."""
    module = types.ModuleType(FAKE_PACKAGE)
    module.__spec__ = importlib.machinery.ModuleSpec(FAKE_PACKAGE, None)
    monkeypatch.setitem(sys.modules, FAKE_PACKAGE, module)
    return module


def _probe():
    return "ran"


def test_requires_packages_accepts_new_enough_version(fake_package):
    fake_package.__version__ = "2.1"
    assert requires_packages({FAKE_PACKAGE: "2.0.0"})(_probe)() == "ran"


def test_requires_packages_rejects_old_version(fake_package):
    fake_package.__version__ = "1.10.3"
    checked = requires_packages({FAKE_PACKAGE: "2.0.0"})(_probe)
    with pytest.raises(ImportError, match=r"too old \(found 1\.10\.3, required >=2\.0\.0\)"):
        checked()


def test_requires_packages_rejects_old_version_on_class_init(fake_package):
    fake_package.__version__ = "2.0.0rc1"

    @requires_packages({FAKE_PACKAGE: "2.0.0"})
    class Reader:
        pass

    with pytest.raises(ImportError, match="too old"):
        Reader()


def test_requires_packages_rejects_missing_package():
    checked = requires_packages({MISSING_PACKAGE: None})(_probe)
    with pytest.raises(ImportError, match="Missing optional dependency"):
        checked()


@pytest.mark.parametrize(
    "attributes",
    [{}, {"__version__": "not-a-version"}, {"__version__": (2, 0)}],
    ids=["absent", "invalid", "not-a-string"],
)
def test_requires_packages_skips_unreadable_version(fake_package, attributes):
    vars(fake_package).update(attributes)
    assert requires_packages({FAKE_PACKAGE: "2.0.0"})(_probe)() == "ran"


def test_requires_packages_checks_once(fake_package):
    fake_package.__version__ = "2.0.0"
    checked = requires_packages({FAKE_PACKAGE: "2.0.0"})(_probe)
    checked()
    fake_package.__version__ = "1.0"
    assert checked() == "ran"


def test_requires_packages_rejects_invalid_minimum(fake_package):
    fake_package.__version__ = "2.0"
    checked = requires_packages({FAKE_PACKAGE: "two"})(_probe)
    with pytest.raises(ValueError, match="Invalid PEP 440 version"):
        checked()
