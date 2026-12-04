import pytest
import os
import time
from pathlib import Path

@pytest.fixture(scope="session")
def jazelle_data_path():
    """
    Returns the path to the private jazelle file from env var.
    Skips tests if not found.
    """
    path = os.environ.get("JAZELLE_TEST_FILE")
    if not path or not os.path.exists(path):
        pytest.skip("JAZELLE_TEST_FILE environment variable not set or file missing.")
    return path

@pytest.fixture(scope="session")
def sample_event(jazelle_data_path):
    """Opens the file and returns the first event for inspection."""
    import jazelle
    with jazelle.open(jazelle_data_path) as f:
        yield f[0] # Return first event


@pytest.fixture
def set_time_zone(monkeypatch):
    """Return a function that sets the process time zone; restore it afterwards."""
    if not hasattr(time, "tzset"):
        pytest.skip("time.tzset is not available on this platform")

    def set_zone(name):
        monkeypatch.setenv("TZ", name)
        time.tzset()

    yield set_zone
    monkeypatch.undo()
    time.tzset()
