import datetime

import pytest
import numpy as np
import jazelle

def test_file_metadata(jazelle_data_path):
    with jazelle.open(jazelle_data_path) as f:
        assert f.fileName is not None
        assert f.getTotalEvents() > 0

def test_read_batch_vs_sequential(jazelle_data_path):
    """Ensure parallel reading yields same result as sequential."""
    with jazelle.open(jazelle_data_path) as f:
        # Read first 10 events sequentially
        seq_events = [f[i] for i in range(10)]
        
        # Read batch parallel
        batch_events = f.read_batch(0, 10, num_threads=2)
        
        assert len(seq_events) == len(batch_events)
        
        # Compare specific values (e.g., run number)
        for s, b in zip(seq_events, batch_events):
            assert s.ieventh.run == b.ieventh.run
            assert s.ieventh.event == b.ieventh.event

def test_to_dict_structure(jazelle_data_path):
    with jazelle.open(jazelle_data_path) as f:
        data = f.to_dict(start=0, count=5, layout='columnar')
        
        assert 'IEVENTH' in data
        assert 'run' in data['IEVENTH']
        assert len(data['IEVENTH']['run']) == 5
        
        # Check offsets exist for families
        if 'MCPART' in data:
            assert '_offsets' in data['MCPART']

@pytest.fixture
def restore_default_num_threads():
    """Reset the global thread default after a test that changes it."""
    yield
    jazelle.set_default_num_threads(None)


def test_default_num_threads_is_exported(restore_default_num_threads):
    jazelle.set_default_num_threads(3)
    assert jazelle.get_default_num_threads() == 3


@pytest.mark.parametrize("num_threads", [-1, -8])
def test_negative_default_num_threads_raises(restore_default_num_threads, num_threads):
    with pytest.raises(ValueError, match="num_threads"):
        jazelle.set_default_num_threads(num_threads)
    assert jazelle.get_default_num_threads() is None


def test_negative_num_threads_raises_before_opening(tmp_path):
    """The check comes first, so a missing file still gives the ValueError."""
    with pytest.raises(ValueError, match="num_threads"):
        jazelle.open(str(tmp_path / "missing.jazelle"), num_threads=-1)


def test_negative_num_threads_raises_per_call(jazelle_data_path):
    with jazelle.open(jazelle_data_path) as f:
        with pytest.raises(ValueError, match="num_threads"):
            f.read_batch(0, 2, num_threads=-1)
        with pytest.raises(ValueError, match="num_threads"):
            f.to_dict(count=2, num_threads=-1)
        with pytest.raises(ValueError, match="num_threads"):
            f.set_num_threads(-1)


PST = datetime.timedelta(hours=-8)
PDT = datetime.timedelta(hours=-7)


@pytest.mark.parametrize("zone", ["America/Los_Angeles", "Asia/Tokyo"])
def test_evttime_is_the_clock_reading_in_utc(jazelle_data_path, set_time_zone, zone):
    set_time_zone(zone)
    with jazelle.open(jazelle_data_path) as f:
        seconds = int(f.to_dict(count=1)["IEVENTH"]["evttime"][0])
        evttime = f[0].ieventh.evttime
    wall_clock = datetime.datetime(1970, 1, 1) + datetime.timedelta(seconds=seconds)
    assert evttime.tzinfo is datetime.timezone.utc
    assert wall_clock - evttime.replace(tzinfo=None) in (PST, PDT)
