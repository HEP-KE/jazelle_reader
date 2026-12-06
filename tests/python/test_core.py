import datetime
import struct

import pytest
import numpy as np
import jazelle


def test_all_names_exist():
    assert [name for name in jazelle.__all__ if not hasattr(jazelle, name)] == []


def test_file_metadata(jazelle_data_path):
    with jazelle.open(jazelle_data_path) as f:
        assert f.fileName is not None
        assert f.getTotalEvents() > 0

def _event_ids(events):
    return [(event.ieventh.run, event.ieventh.event) for event in events]


def _sequential_event_ids(f):
    f.rewind()
    events = []
    while (event := f.read()) is not None:
        events.append(event)
    return _event_ids(events)


def test_parallel_reads_return_every_event(jazelle_data_path):
    """Parallel reads of the whole file match a sequential read, event by event.

    Several passes over the whole file fill the reader threads' queues, where
    events used to be lost and returned empty.
    """
    with jazelle.open(jazelle_data_path, num_threads=8) as f:
        expected = _sequential_event_ids(f)
        for _ in range(3):
            assert _event_ids(f.read_batch()) == expected
            header = f.to_dict()["IEVENTH"]
            assert list(zip(header["run"].tolist(), header["event"].tolist())) == expected


@pytest.mark.parametrize("count", [5, 37])
def test_short_parallel_reads_return_every_event(jazelle_data_path, count):
    """Batches too short to give each of eight threads a full share."""
    with jazelle.open(jazelle_data_path) as f:
        expected = _sequential_event_ids(f)[3 : 3 + count]
        assert _event_ids(f.read_batch(3, count, num_threads=8)) == expected


def test_index_reads_events_in_any_order(jazelle_data_path):
    """Indexing moves forward and back, by one event and by many."""
    with jazelle.open(jazelle_data_path) as f:
        expected = _sequential_event_ids(f)
        n = len(f)
        order = [5, 6, 8, 7, 0, n - 1, 3, 3, n // 2]
        assert _event_ids([f[i] for i in order]) == [expected[i] for i in order]


def test_read_batch_stops_at_the_end_of_the_file(jazelle_data_path):
    with jazelle.open(jazelle_data_path) as f:
        n = len(f)
        assert _event_ids(f.read_batch(n - 3, 10)) == _event_ids([f[n - 3], f[n - 2], f[n - 1]])
        assert f.read_batch(n, 5) == []


def test_read_batch_negative_start_raises(jazelle_data_path):
    with jazelle.open(jazelle_data_path) as f, pytest.raises(IndexError):
        f.read_batch(-5, 3)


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


# A VMS time counts 100 ns intervals from 1858-11-17 00:00, 40,587 days before
# 1970-01-01 00:00 (OpenVMS Programming Concepts Manual, V7.3, Sec. 27.1).
VMS_TICKS_PER_SECOND = 10**7
VMS_EPOCH_TO_1970_SECONDS = 40_587 * 86_400


def _seconds_since_1970(vms_time):
    return vms_time // VMS_TICKS_PER_SECOND - VMS_EPOCH_TO_1970_SECONDS


def test_times_count_from_the_vms_epoch(jazelle_data_path):
    """Times are the stored VMS times less exactly 3,506,716,800 s."""
    with open(jazelle_data_path, "rb") as stream:
        head = stream.read(1 << 21)
    with jazelle.open(jazelle_data_path) as f:
        header = f.to_dict(count=20)["IEVENTH"]
        created, modified = f.creationDate, f.modifiedDate
    # The file header holds "JAZELLE", a 4-byte flag, then the two dates.
    created_vms, modified_vms = struct.unpack_from("<qq", head, head.index(b"JAZELLE") + 12)
    assert created == datetime.datetime(1970, 1, 1) + datetime.timedelta(seconds=_seconds_since_1970(created_vms))
    assert modified == datetime.datetime(1970, 1, 1) + datetime.timedelta(seconds=_seconds_since_1970(modified_vms))
    # An event header holds the run and event numbers, then the time.
    position = 0
    for run, event, seconds in zip(header["run"].tolist(), header["event"].tolist(), header["evttime"].tolist()):
        position = head.index(struct.pack("<ii", run, event), position)
        (vms_time,) = struct.unpack_from("<q", head, position + 8)
        assert seconds == _seconds_since_1970(vms_time)


@pytest.mark.parametrize(
    "key",
    [
        pytest.param(slice(2, 5), id="range"),
        pytest.param(slice(None, 3), id="head"),
        pytest.param(slice(-3, None), id="tail"),
        pytest.param(slice(1, 10, 3), id="step"),
        pytest.param(slice(6, 0, -2), id="reverse"),
        pytest.param(slice(5, 2), id="empty"),
        pytest.param(slice(10**9, None), id="past-end"),
        pytest.param(slice(-(10**9), None, -1), id="empty-reverse"),
        pytest.param(slice(None, None, 10**12), id="step-past-end"),
    ],
)
def test_slice_reads_the_events_of_its_indices(jazelle_data_path, key):
    with jazelle.open(jazelle_data_path) as f:
        expected = [f[index] for index in range(*key.indices(len(f)))]
        assert _event_ids(f[key]) == _event_ids(expected)


@pytest.mark.parametrize("step", [7, -5])
def test_strided_slice_of_the_whole_file(jazelle_data_path, step):
    with jazelle.open(jazelle_data_path, num_threads=8) as f:
        assert _event_ids(f[::step]) == _sequential_event_ids(f)[::step]


@pytest.mark.parametrize("key", [slice(2, 5), slice(1, 9, 3)], ids=["range", "step"])
def test_slice_leaves_the_read_position(jazelle_data_path, key):
    with jazelle.open(jazelle_data_path) as f:
        expected = _event_ids([f[2]])
        f.rewind()
        f.read()
        f.read()
        f[key]
        assert _event_ids([f.read()]) == expected


def test_index_accepts_numpy_integers(jazelle_data_path):
    with jazelle.open(jazelle_data_path) as f:
        assert _event_ids([f[np.int64(2)]]) == _event_ids([f[2]])


def test_non_integer_index_raises(jazelle_data_path):
    with jazelle.open(jazelle_data_path) as f, pytest.raises(TypeError):
        f[1.5]
