"""
Readings of the SLD online VAX clock as datetimes.

The clock kept US Pacific local time, so a decoded VMS time is a wall-clock
reading, counted in seconds from 1970-01-01 00:00 on that clock. It is not a
Unix timestamp: UTC is 7 h (PDT) or 8 h (PST) later.
"""

import datetime
import zoneinfo

# ----------------------------------------------------------------------------
# Clock
# ----------------------------------------------------------------------------

# Zero of the decoded seconds: JazelleStream::readDate (src/JazelleStream.cpp)
# counts VMS times from 1970-01-01 00:00 on the same clock.
_WALL_CLOCK_EPOCH = datetime.datetime(1970, 1, 1)

# ----------------------------------------------------------------------------
# Time zone
# ----------------------------------------------------------------------------

# Readings are converted to UTC with the America/Los_Angeles rules of the tz
# database: the system's, or else that of the tzdata package, a dependency for
# systems without one, as recommended in
# https://docs.python.org/3.9/library/zoneinfo.html#data-sources
# A reading in the hour that repeats when the clock goes back is taken as the
# first one, in PDT (fold=0).
_PACIFIC_ZONE_KEY = "America/Los_Angeles"

# Clock set-backs later than the tz database's 02:00. On 1997-10-26 the clock
# went from 03:01:34 PDT (run 39803, event 6556) to 02:05:07 PST (event 6637).
# The tz database puts every reading from 02:00 that day on PST, so readings
# from 02:00 up to the last event before the set-back are converted from PDT.
# Each entry is (02:00 on the night of the change, (run, event) of that event).
_LATE_SET_BACKS = (
    (datetime.datetime(1997, 10, 26, 2), (39803, 6556)),
)
_PDT = datetime.timezone(datetime.timedelta(hours=-7), "PDT")


def wall_clock_datetime(seconds: int) -> datetime.datetime:
    """
    Return a decoded VMS time as the reading of the VAX clock.

    Parameters
    ----------
    seconds : int
        Seconds since 1970-01-01 00:00 on the VAX clock.

    Returns
    -------
    datetime.datetime
        The naive reading. Unlike ``datetime.fromtimestamp``, it does not
        depend on the time zone of the computer that runs the code.
    """
    return _WALL_CLOCK_EPOCH + datetime.timedelta(seconds=seconds)


def utc_time(wall_clock: datetime.datetime, run: int, event: int) -> datetime.datetime:
    """
    Return the UTC time of a VAX clock reading in US Pacific time.

    Parameters
    ----------
    wall_clock : datetime.datetime
        Naive reading of the VAX clock.
    run, event : int
        Run and event number, which decide between PDT and PST on a night
        when the clock was set back later than the tz database's 02:00.

    Returns
    -------
    datetime.datetime
        The time with tzinfo ``datetime.timezone.utc``.
    """
    zone: datetime.tzinfo = zoneinfo.ZoneInfo(_PACIFIC_ZONE_KEY)
    for change, last_pdt_event in _LATE_SET_BACKS:
        if (
            wall_clock.date() == change.date()
            and wall_clock >= change
            and (run, event) <= last_pdt_event
        ):
            zone = _PDT
            break
    return wall_clock.replace(tzinfo=zone).astimezone(datetime.timezone.utc)
