"""Checks of MCBEAM, the generated beams (run with any file as JAZELLE_TEST_FILE).

MCBEAM follows PHEVCL in MC records and is absent from data records.
"""

import math

import jazelle
import pytest

N_EVENTS = 300
MCBEAM_BYTES = 76
LABEL = b"XBEAM   "
ZERO_SLOTS = ((20, 28), (40, 48), (56, 64))
"""Byte ranges that are 0 in every record and that the reader skips."""
BEAM_ENERGY_RANGE = (45.0, 46.5)
ECM_RANGE = (90.0, 92.5)
"""GeV."""
FLOAT_TOLERANCE = 3e-5
"""GeV. Sums of 32-bit floats near 91 GeV, and the invariant mass, agree to about 1e-5."""
MAX_PRIMARY_DIFFERENCE = 2e-3
"""GeV. Summed energy and z momentum of the MCPART primaries against the e+e- system."""


def _events(path):
    with jazelle.open(path) as handle:
        for index in range(min(N_EVENTS, handle.getTotalEvents())):
            yield handle, handle[index]


def _mc_beams(path):
    with jazelle.open(path) as handle:
        if len(handle[0].mcbeam) == 0:
            pytest.skip("JAZELLE_TEST_FILE is not a Monte Carlo file.")
        for index in range(min(N_EVENTS, handle.getTotalEvents())):
            event = handle[index]
            yield event.mcbeam[0].to_dict(), event


def test_mcbeam_follows_phevcl(jazelle_data_path):
    for handle, event in _events(jazelle_data_path):
        families = {f["name"]: f for f in handle.getWalkReport()["families"]}
        mcbeam = families["MCBEAM"]
        assert len(event.mcbeam) == mcbeam["count"] == handle.toc.n_mcbeam
        assert mcbeam["start"] == families["PHEVCL"]["end"]
        assert mcbeam["end"] - mcbeam["start"] == MCBEAM_BYTES * mcbeam["count"]
        if mcbeam["count"]:
            buffer = bytes(handle.dumpBinary())
            assert buffer[mcbeam["start"] : mcbeam["start"] + len(LABEL)] == LABEL
            for begin, end in ZERO_SLOTS:
                assert buffer[mcbeam["start"] + begin : mcbeam["start"] + end] == bytes(end - begin)


def test_beam_identities(jazelle_data_path):
    for beam, _ in _mc_beams(jazelle_data_path):
        assert beam["beam1_pz"] == -beam["beam1_e"]
        assert beam["beam2_pz"] == beam["beam2_e"]
        assert beam["pz_total"] == pytest.approx(beam["beam1_pz"] + beam["beam2_pz"], abs=FLOAT_TOLERANCE)
        assert beam["e_total"] == pytest.approx(beam["beam1_e"] + beam["beam2_e"], abs=FLOAT_TOLERANCE)
        mass = math.sqrt(beam["e_total"] ** 2 - beam["pz_total"] ** 2)
        assert beam["ecm"] == pytest.approx(mass, abs=FLOAT_TOLERANCE)
        for energy in (beam["beam1_e"], beam["beam2_e"]):
            assert BEAM_ENERGY_RANGE[0] < energy < BEAM_ENERGY_RANGE[1]
        assert ECM_RANGE[0] < beam["ecm"] < ECM_RANGE[1]


def test_ip_and_helicity_equal_other_banks(jazelle_data_path):
    for beam, event in _mc_beams(jazelle_data_path):
        head = event.mchead[0].to_dict()
        assert (beam["ip_x"], beam["ip_y"], beam["ip_z"]) == (head["ipx"], head["ipy"], head["ipz"])
        assert beam["helicity"] in (-1.0, 1.0)
        assert beam["helicity"] == event.phbm[0].to_dict()["pol"]


def test_primaries_carry_the_system_momentum(jazelle_data_path):
    for beam, event in _mc_beams(jazelle_data_path):
        primaries = [p.to_dict() for p in event.mcpart if p.to_dict()["parent_id"] == 0]
        assert sum(p["e"] for p in primaries) == pytest.approx(beam["e_total"], abs=MAX_PRIMARY_DIFFERENCE)
        assert sum(p["pz"] for p in primaries) == pytest.approx(-beam["pz_total"], abs=MAX_PRIMARY_DIFFERENCE)


def test_mcbeam_in_the_arrays(jazelle_data_path):
    with jazelle.open(jazelle_data_path) as handle:
        is_mc = len(handle[0].mcbeam) > 0
        arrays = handle.to_arrays(start=0, count=10)
    if not is_mc:
        pytest.skip("JAZELLE_TEST_FILE is not a Monte Carlo file.")
    assert set(arrays["MCBEAM"].fields) == {
        "id", "ip_x", "ip_y", "ip_z", "pz_total", "e_total", "ecm",
        "beam1_pz", "beam1_e", "beam2_pz", "beam2_e", "helicity",
    }
    assert all(len(entries) == 1 for entries in arrays["MCBEAM"])


@pytest.mark.parametrize("name", ["MCBEAM", "mcbeam"])
def test_mcbeam_by_name(jazelle_data_path, name):
    with jazelle.open(jazelle_data_path) as handle:
        event = handle[0]
        assert len(event.getFamily(name)) == handle.toc.n_mcbeam
