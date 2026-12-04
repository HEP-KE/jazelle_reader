import datetime

import pytest
from jazelle.vax_clock import utc_time, wall_clock_datetime


@pytest.mark.parametrize("zone", ["UTC", "America/Los_Angeles", "Asia/Tokyo"])
def test_wall_clock_datetime_ignores_time_zone(set_time_zone, zone):
    set_time_zone(zone)
    value = wall_clock_datetime(868809190)
    assert value == datetime.datetime(1997, 7, 13, 15, 53, 10)
    assert value.tzinfo is None


@pytest.mark.parametrize(
    ("clock_reading", "run", "event", "expected"),
    [
        pytest.param("1997-07-13 15:53:10", 1, 1, "1997-07-13T22:53:10+00:00", id="summer"),
        pytest.param("1997-01-15 12:00:00", 1, 1, "1997-01-15T20:00:00+00:00", id="winter"),
        pytest.param("1985-07-01 12:00:00", 1, 1, "1985-07-01T19:00:00+00:00", id="summer-1985"),
        pytest.param("1998-04-05 01:59:59", 1, 1, "1998-04-05T09:59:59+00:00", id="before-spring-change"),
        pytest.param("1998-04-05 03:46:40", 1, 1, "1998-04-05T10:46:40+00:00", id="after-spring-change"),
        pytest.param("1996-10-27 01:30:00", 1, 1, "1996-10-27T08:30:00+00:00", id="repeated-hour"),
        pytest.param("1996-10-27 02:00:00", 1, 1, "1996-10-27T10:00:00+00:00", id="after-autumn-change"),
        pytest.param("1997-10-26 01:30:00", 39803, 1, "1997-10-26T08:30:00+00:00", id="before-02-1997"),
        pytest.param("1997-10-26 02:30:00", 39803, 6500, "1997-10-26T09:30:00+00:00", id="late-set-back-1997"),
        pytest.param("1997-10-26 03:01:34", 39803, 6556, "1997-10-26T10:01:34+00:00", id="last-pdt-1997"),
        pytest.param("1997-10-26 02:05:07", 39803, 6637, "1997-10-26T10:05:07+00:00", id="first-pst-1997"),
        pytest.param("1997-10-26 02:30:00", 39804, 1, "1997-10-26T10:30:00+00:00", id="next-run-1997"),
    ],
)
def test_utc_time(clock_reading, run, event, expected):
    value = utc_time(datetime.datetime.fromisoformat(clock_reading), run, event)
    assert value.isoformat() == expected
    assert value.tzinfo is datetime.timezone.utc
