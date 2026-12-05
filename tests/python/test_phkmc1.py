"""Checks of PHKMC1 and of the PHBM after it (run with an MC file as JAZELLE_TEST_FILE).

PHKMC1 sits between PHKCHRG and PHBM in MC records. Each bank links a generated particle to
a calorimeter cluster and matches one MCPNT bank with the KAL reason bit.
"""

import jazelle
import numpy as np
import pytest

N_EVENTS = 200
PHKMC1_BYTES = 24
"""Bytes per relation: 20 in pass 1 and 4 in pass 2."""
KAL_REASON = 1 << 8
"""MCPNT reason bit of a calorimeter contribution (MCPNT::Reason::KAL)."""
MC_DECM = 0.05
MC_DPOS_XY = 3.5e-4
MC_DPOS_ZZ = 0.07
"""GeV and cm: the fixed values the MC PHBM carries (tools/bank_lab/specs/PHBM.yaml)."""
ECM_RANGE = (89.5, 93.0)
MIN_IP_Z_CORRELATION = 0.5


def _mc_events(path):
    with jazelle.open(path) as handle:
        if len(handle[0].mcpart) == 0:
            pytest.skip("JAZELLE_TEST_FILE is not a Monte Carlo file.")
        for index in range(min(N_EVENTS, handle.getTotalEvents())):
            yield handle, handle[index]


def test_phkmc1_fills_its_place_before_phbm(jazelle_data_path):
    for handle, event in _mc_events(jazelle_data_path):
        families = {f["name"]: f for f in handle.getWalkReport()["families"]}
        phkmc1 = families["PHKMC1"]
        assert len(event.phkmc1) == phkmc1["count"] == handle.toc.n_phkmc1
        assert phkmc1["start"] == families["PHKCHRG"]["end"]
        assert phkmc1["end"] - phkmc1["start"] == PHKMC1_BYTES * phkmc1["count"]
        assert families["PHBM"]["start"] == phkmc1["end"]


def test_relations_link_banks_of_the_record(jazelle_data_path):
    for _, event in _mc_events(jazelle_data_path):
        for relation in event.phkmc1:
            assert event.mcpart.find(relation.mcpart_id) is not None
            assert event.phklus.find(relation.phklus_id) is not None


def test_relations_equal_the_calorimeter_mcpnt_banks(jazelle_data_path):
    for _, event in _mc_events(jazelle_data_path):
        mcpnt = {}
        for bank in event.mcpnt:
            if bank.to_dict()["reason"] & KAL_REASON:
                point = event.phpoint.find(bank.to_dict()["phpoint_id"]).to_dict()
                mcpnt[(bank.to_dict()["mcpart_id"], point["phklus_id"])] = bank.to_dict()["econtrib"]
        relations = {(r.mcpart_id, r.phklus_id): r.e for r in event.phkmc1}
        assert relations == mcpnt


def test_mc_phbm_carries_the_generator_values(jazelle_data_path):
    beams, ip_z = [], []
    for _, event in _mc_events(jazelle_data_path):
        beams.append(event.phbm[0].to_dict())
        ip_z.append(event.mchead[0].to_dict()["ipz"])
    ecm = np.array([b["ecm"] for b in beams])
    assert np.all((ecm > ECM_RANGE[0]) & (ecm < ECM_RANGE[1]))
    for beam in beams:
        assert beam["decm"] == pytest.approx(MC_DECM)
        assert beam["pos"][:2] == [0.0, 0.0]
        assert beam["dpos"][0] == beam["dpos"][2] == pytest.approx(MC_DPOS_XY)
        assert beam["dpos"][5] == pytest.approx(MC_DPOS_ZZ)
        assert abs(beam["pol"]) == 1.0
        assert beam["dpol"] == 0.0
        assert beam["pol_dt"] == 0.0
    pos_z = [b["pos"][2] for b in beams]
    assert np.corrcoef(pos_z, ip_z)[0, 1] > MIN_IP_Z_CORRELATION
