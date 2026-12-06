"""Field names of PHKCHRG and PHWMC (run with a file as JAZELLE_TEST_FILE)."""

import jazelle
import pytest

N_EVENTS = 50

PHKCHRG_KEYS = {"id", "phchrg_id", "phklus_id", "match_probability", "polar_pull", "azimuthal_pull"}
PHWMC_KEYS = {"id", "word1", "phwic_id", "total_hits", "n_pairs", "pairs"}
PAIR_KEYS = {"contribution_code", "n_hits", "mcpart_id"}
CONTRIBUTION_CODES = {0, 1, 11}
NO_PARTICLE_CODE = 11


def _events(path):
    with jazelle.open(path) as handle:
        for index in range(min(N_EVENTS, handle.getTotalEvents())):
            yield handle[index]


def _first_phkchrg(path):
    for event in _events(path):
        if len(event.phkchrg):
            return event.phkchrg
    pytest.skip("No PHKCHRG bank in the first events.")


def _first_phwmc(path):
    for event in _events(path):
        family = event.getFamily("PHWMC")
        if len(family):
            return family
    pytest.skip("No PHWMC bank in the first events (data file).")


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


def test_phwmc_uses_the_current_names(jazelle_data_path):
    for bank in _first_phwmc(jazelle_data_path):
        fields = bank.to_dict()
        assert set(fields) == PHWMC_KEYS
        assert fields["phwic_id"] == bank.phwic_id == bank.id
        assert fields["total_hits"] == bank.total_hits
        pairs = bank.pairs
        assert fields["pairs"] == pairs
        assert len(pairs) == bank.n_pairs == bank.word1
        assert sum(pair["n_hits"] for pair in pairs) == bank.total_hits
        for pair in pairs:
            assert set(pair) == PAIR_KEYS
            assert pair["contribution_code"] in CONTRIBUTION_CODES
            if pair["contribution_code"] == NO_PARTICLE_CODE:
                assert pair["mcpart_id"] == 0
