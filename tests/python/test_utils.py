"""Tests for the PEP 440 version key in jazelle.utils."""

import random

import pytest
from jazelle.utils import version_key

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
