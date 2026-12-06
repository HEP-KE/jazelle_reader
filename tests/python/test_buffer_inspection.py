"""Tests for the buffer-inspection API: walk report and record header."""

import jazelle

N_EVENTS = 20
TOC_BYTES = 72


def test_walk_report_is_ordered_and_contiguous(jazelle_data_path):
    with jazelle.open(jazelle_data_path) as f:
        for index in range(min(N_EVENTS, f.getTotalEvents())):
            assert f.loadEventBuffer(index)
            report = f.getWalkReport()
            families = report["families"]

            assert report["error"] == ""
            assert families[0]["name"] == "MCHEAD"
            assert families[0]["start"] == 0
            for previous, current in zip(families, families[1:]):
                assert previous["end"] == current["start"]
            assert families[-1]["name"] == "PHVXOV"
            assert families[-1]["end"] == report["end_offset"] == report["buffer_size"]


def test_walk_report_matches_family_offsets(jazelle_data_path):
    with jazelle.open(jazelle_data_path) as f:
        assert f.loadEventBuffer(0)
        report = f.getWalkReport()
        starts = {family["name"]: family["start"] for family in report["families"]}
        assert starts == f.getBankFamilyOffsets()


def test_walk_report_counts_follow_toc(jazelle_data_path):
    with jazelle.open(jazelle_data_path) as f:
        assert f.loadEventBuffer(0)
        counts = {family["name"]: family["count"] for family in f.getWalkReport()["families"]}
        assert counts["MCPART"] == f.toc.n_mcpart
        assert counts["PHCHRG"] == f.toc.n_phchrg
        assert counts["PHKMC1"] == f.toc.n_phkmc1
        assert counts["PHBM"] == f.toc.n_phbm
        assert counts["PHEVCL"] == f.toc.n_phevcl
        assert counts["MCBEAM"] == f.toc.n_mcbeam
        assert counts["GAP_WORD"] == 1
        assert counts["PHVXOV"] == f.toc.n_phvxov


def test_record_header_describes_loaded_buffer(jazelle_data_path):
    with jazelle.open(jazelle_data_path) as f:
        assert f.loadEventBuffer(0)
        header = f.getRecordHeader()
        assert header["format"] == "MINIDST"
        assert header["datsiz"] == f.getWalkReport()["buffer_size"]
        if header["datrec"] == 0:
            assert header["datoff"] - header["tocoff1"] == TOC_BYTES

