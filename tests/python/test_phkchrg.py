"""Field names of PHKCHRG (run with a file as JAZELLE_TEST_FILE)."""

import jazelle
import pytest

N_EVENTS = 50
PHKCHRG_KEYS = {"id", "phchrg_id", "phklus_id", "match_probability", "polar_pull", "azimuthal_pull"}


def _first_phkchrg(path):
    with jazelle.open(path) as handle:
        for index in range(min(N_EVENTS, handle.getTotalEvents())):
            event = handle[index]
            if len(event.phkchrg):
                return event.phkchrg
    pytest.skip("No PHKCHRG bank in the first events.")


def test_phkchrg_dicts_use_the_current_names(jazelle_data_path):
    family = _first_phkchrg(jazelle_data_path)
    assert set(family[0].to_dict()) == PHKCHRG_KEYS
    assert set(jazelle.PHKCHRG.bulk_extract(family)) == PHKCHRG_KEYS


def test_phkchrg_file_dict_and_arrays_use_the_current_names(jazelle_data_path):
    with jazelle.open(jazelle_data_path) as handle:
        fields = handle.to_dict(count=N_EVENTS)["PHKCHRG"]
        arrays = handle.to_arrays(0, N_EVENTS)
    assert set(fields) - {"_offsets"} == PHKCHRG_KEYS
    assert set(arrays["PHKCHRG"].fields) == PHKCHRG_KEYS
