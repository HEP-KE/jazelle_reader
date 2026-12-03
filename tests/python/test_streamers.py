import pytest
import os
import sys
import numpy as np
import jazelle
import awkward as ak
from jazelle.converters import dict_to_awkward

@pytest.mark.parametrize("fmt", ["parquet", "h5", "json"])
def test_export_cycle(jazelle_data_path, tmp_path, fmt):
    """Test Read -> Write -> Read Back cycle."""
    output_file = tmp_path / f"output.{fmt}"
    
    # 1. Write
    with jazelle.open(jazelle_data_path) as f:
        # Process small chunk
        if fmt == "h5":
            f.to_hdf5(str(output_file), start=0, count=10)
        elif fmt == "parquet":
            f.to_parquet(str(output_file), start=0, count=10)
        elif fmt == "json":
            f.to_json(str(output_file), start=0, count=10)

    assert output_file.exists()
    assert output_file.stat().st_size > 0

    # 2. Read Back (using specific streamers)
    if fmt == "parquet":
        arr = jazelle.from_parquet(str(output_file))
        assert len(arr) == 10
        assert "IEVENTH" in arr.fields
    elif fmt == "h5":
        arr = jazelle.from_hdf5(str(output_file))
        assert len(arr) == 10
    elif fmt == "json":
        arr = jazelle.from_json(str(output_file))
        assert len(arr) == 10


def _columnar_dict():
    """Five events in the layout of ``to_dict()``, with 2, 0, 3, 1 and 0 tracks."""
    return {
        "IEVENTH": {"run": np.array([1, 1, 2, 2, 3], dtype=np.int32)},
        "PHCHRG": {
            "_offsets": np.array([0, 2, 2, 5, 6, 6], dtype=np.int64),
            "charge": np.array([1, -1, 1, 1, -1, 1], dtype=np.int16),
        },
    }


def test_from_json_reads_str_path(tmp_path):
    events = dict_to_awkward(_columnar_dict())
    path = tmp_path / "events.json"
    jazelle.to_json(events, str(path))

    assert jazelle.from_json(str(path)).to_list() == events.to_list()
    assert jazelle.from_json(path).to_list() == events.to_list()


@pytest.mark.parametrize(
    "select",
    [
        pytest.param(lambda events: events[ak.num(events.PHCHRG) >= 1], id="masked"),
        pytest.param(lambda events: events[1:4], id="sliced"),
    ],
)
def test_hdf5_writes_selected_events_only(tmp_path, select):
    h5py = pytest.importorskip("h5py")
    selected = select(dict_to_awkward(_columnar_dict()))
    path = tmp_path / "selected.h5"
    jazelle.to_hdf5(selected, str(path))

    with h5py.File(path, "r") as f:
        assert len(f["jazelle_events/IEVENTH/run"]) == len(selected)
        assert len(f["jazelle_events/PHCHRG/charge"]) == ak.sum(ak.num(selected.PHCHRG))
    assert jazelle.from_hdf5(str(path)).to_list() == selected.to_list()


def test_hdf5_writes_dict_without_awkward(tmp_path, monkeypatch):
    h5py = pytest.importorskip("h5py")
    data = _columnar_dict()
    monkeypatch.setitem(sys.modules, "awkward", None)
    path = tmp_path / "events.h5"
    jazelle.to_hdf5(data, str(path))

    with h5py.File(path, "r") as f:
        np.testing.assert_array_equal(
            f["jazelle_events/PHCHRG/charge"][:], data["PHCHRG"]["charge"]
        )
