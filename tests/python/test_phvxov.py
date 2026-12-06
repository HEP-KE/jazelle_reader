"""Checks of the gap word and of PHVXOV with its hits (run with any file as JAZELLE_TEST_FILE).

The gap word follows PHEVCL in data and MCBEAM in MC, and the PHVXOV banks close the record.
"""

import math

import jazelle
import pytest

N_EVENTS = 300
GAP_WORD_BYTES = 4
HEADER_BYTES = 16
HIT_BYTES = 80
HIT_ZERO_SLOTS = ((36, 44), (48, 52), (64, 68))
"""Byte ranges of a hit that are 0 in every record and that the reader skips."""
N_CCDS = 96
LAYER_FIRST_CCDS = (1, 25, 57)
LAYER_BOUNDARY_RADII = (3.39, 4.37)
"""cm, between the largest hit radius of one layer and the smallest of the next."""
CCD_WIDTH, CCD_LENGTH = 1.6, 8.0
"""cm, the ranges of the local coordinates u and v."""
LOCAL_TOLERANCE = 1e-3
"""cm."""
MIN_PARITY_Z = 1.0
"""cm. The two CCDs of a ladder meet within a few millimetres of z = 0."""
NO_PARTICLE = -9999
MIN_MCPART_SHARE = 0.999
"""Share of MC hits with a particle whose id is an MCPART id."""
VARIANCE_RTOL = 1e-4
AZIMUTH_SHARE_TOLERANCE = 1e-5


def _events(path):
    with jazelle.open(path) as handle:
        for index in range(min(N_EVENTS, handle.getTotalEvents())):
            yield handle, handle[index]


def _layer(ccd):
    return sum(ccd >= first for first in LAYER_FIRST_CCDS)


def test_gap_word_and_phvxov_close_the_record(jazelle_data_path):
    for handle, event in _events(jazelle_data_path):
        report = handle.getWalkReport()
        families = {f["name"]: f for f in report["families"]}
        gap, phvxov = families["GAP_WORD"], families["PHVXOV"]
        assert gap["start"] == families["MCBEAM"]["end"]
        assert gap["end"] - gap["start"] == GAP_WORD_BYTES
        buffer = bytes(handle.dumpBinary())
        assert buffer[gap["start"] : gap["end"]] == bytes(GAP_WORD_BYTES)
        assert report["families"][-1]["name"] == "PHVXOV"
        assert phvxov["start"] == gap["end"]
        assert phvxov["end"] == report["end_offset"] == report["buffer_size"]
        assert len(event.phvxov) == phvxov["count"] == handle.toc.n_phvxov
        size = HEADER_BYTES * len(event.phvxov) + HIT_BYTES * len(event.phvxovhit)
        assert phvxov["end"] - phvxov["start"] == size


def test_headers_and_hits_follow_each_other(jazelle_data_path):
    for handle, event in _events(jazelle_data_path):
        buffer = bytes(handle.dumpBinary())
        offset = {f["name"]: f for f in handle.getWalkReport()["families"]}["PHVXOV"]["start"]
        banks = [bank.to_dict() for bank in event.phvxov]
        hits = iter(hit.to_dict() for hit in event.phvxovhit)
        assert [bank["id"] for bank in banks] == list(range(1, len(banks) + 1))
        assert [hit.id for hit in event.phvxovhit] == list(range(1, len(event.phvxovhit) + 1))
        for bank in banks:
            header = buffer[offset : offset + HEADER_BYTES]
            assert header[12:16] == header[4:8]
            offset += HEADER_BYTES
            for _ in range(bank["n_hits"]):
                assert next(hits)["phvxov_id"] == bank["id"]
                for begin, end in HIT_ZERO_SLOTS:
                    assert buffer[offset + begin : offset + end] == bytes(end - begin)
                offset += HIT_BYTES
        assert next(hits, None) is None


def test_linked_banks_hold_the_vxd_hits_of_their_track(jazelle_data_path):
    for _, event in _events(jazelle_data_path):
        nhitv = {track.to_dict()["id"]: track.to_dict()["nhitv"] for track in event.phchrg}
        for bank in event.phvxov:
            bank = bank.to_dict()
            if bank["phchrg_id"]:
                assert bank["n_hits"] == nhitv[bank["phchrg_id"]]


def test_hit_positions_follow_the_ccd_numbering(jazelle_data_path):
    for _, event in _events(jazelle_data_path):
        layers = {}
        for hit in event.phvxovhit:
            hit = hit.to_dict()
            assert 1 <= hit["ccd"] <= N_CCDS
            layer = _layer(hit["ccd"])
            radius = math.hypot(hit["x"], hit["y"])
            assert sum(radius > r for r in LAYER_BOUNDARY_RADII) == layer - 1
            assert layer >= layers.get(hit["phvxov_id"], 1)
            layers[hit["phvxov_id"]] = layer
            if abs(hit["z"]) > MIN_PARITY_Z:
                assert (hit["ccd"] % 2 == 1) == (hit["z"] < 0)
            assert -LOCAL_TOLERANCE <= hit["u"] <= CCD_WIDTH + LOCAL_TOLERANCE
            assert -LOCAL_TOLERANCE <= hit["v"] <= CCD_LENGTH + LOCAL_TOLERANCE


def test_covariance_holds_the_cluster_errors(jazelle_data_path):
    for _, event in _events(jazelle_data_path):
        for hit in event.phvxovhit:
            hit = hit.to_dict()
            rphi = (2 * hit["sigma_u"]) ** 2
            assert hit["var_xx"] + hit["var_yy"] == pytest.approx(rphi, rel=VARIANCE_RTOL)
            assert hit["var_zz"] == pytest.approx((2 * hit["sigma_v"]) ** 2, rel=VARIANCE_RTOL)
            share = math.sin(math.atan2(hit["y"], hit["x"])) ** 2
            assert hit["var_xx"] / rphi == pytest.approx(share, abs=AZIMUTH_SHARE_TOLERANCE)


def test_truth_words(jazelle_data_path):
    with_particle = in_mcpart = 0
    for _, event in _events(jazelle_data_path):
        mcpart_ids = {particle.to_dict()["id"] for particle in event.mcpart}
        for hit in event.phvxovhit:
            hit = hit.to_dict()
            no_truth = hit["u_true"] == hit["v_true"] == 0.0
            assert (hit["mcpart_id"] == NO_PARTICLE) == no_truth
            if not mcpart_ids:
                assert hit["mcpart_id"] == NO_PARTICLE and hit["w_true"] == 0.0
            elif hit["mcpart_id"] != NO_PARTICLE:
                with_particle += 1
                in_mcpart += hit["mcpart_id"] in mcpart_ids
    if with_particle:
        assert in_mcpart >= MIN_MCPART_SHARE * with_particle
