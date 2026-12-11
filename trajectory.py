"""Deterministic TLE trajectory snapshot generation."""
from datetime import timedelta
from typing import Callable


def generate_hourly_snapshots(tle_file_path, start_time, end_time,
                              satellite_factory: Callable | None = None,
                              julian_day: Callable | None = None):
    """Generate snapshots independently for each complete three-line TLE record.

    Factories are injectable so tests do not require SGP4 or external data.
    """
    if satellite_factory is None:
        from sgp4.api import Satrec
        satellite_factory = Satrec.twoline2rv
    if julian_day is None:
        from sgp4.api import jday
        julian_day = jday

    snapshots = []
    with open(tle_file_path, 'r', encoding='utf-8') as file:
        lines = file.readlines()
    for i in range(0, len(lines) - 2, 3):
        line1, line2 = lines[i + 1].strip(), lines[i + 2].strip()
        satellite = satellite_factory(line1, line2)
        current_time = start_time
        while current_time <= end_time:
            jd, fr = julian_day(current_time.year, current_time.month,
                                current_time.day, current_time.hour,
                                current_time.minute, current_time.second)
            error, position, velocity = satellite.sgp4(jd, fr)
            if error == 0:
                snapshots.append({'time': current_time, 'x': position[0],
                    'y': position[1], 'z': position[2], 'vx': velocity[0],
                    'vy': velocity[1], 'vz': velocity[2]})
            current_time += timedelta(hours=1)
    return snapshots
