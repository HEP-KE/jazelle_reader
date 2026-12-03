import pytest
import os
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
