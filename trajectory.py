"""Deterministic helpers for generating satellite trajectory snapshots."""
from datetime import timedelta


def generate_hourly_snapshots(tle_file_path, start_time, end_time, *, satrec_cls=None, jday_fn=None):
    """Generate hourly position/velocity snapshots for every complete TLE record."""
    if satrec_cls is None:
        from sgp4.api import Satrec as satrec_cls
    if jday_fn is None:
        from sgp4.api import jday as jday_fn

    snapshots = []
    with open(tle_file_path, "r", encoding="utf-8") as file:
        lines = file.readlines()

    for i in range(0, len(lines), 3):
        if i + 2 >= len(lines):
            break
        satellite = satrec_cls.twoline2rv(lines[i + 1].strip(), lines[i + 2].strip())
        # Each TLE is an independent propagation: never carry the prior record's clock.
        current_time = start_time
        while current_time <= end_time:
            jd, fr = jday_fn(current_time.year, current_time.month, current_time.day,
                             current_time.hour, current_time.minute, current_time.second)
            error, position, velocity = satellite.sgp4(jd, fr)
            if error == 0:
                snapshots.append({
                    "time": current_time,
                    "x": position[0], "y": position[1], "z": position[2],
                    "vx": velocity[0], "vy": velocity[1], "vz": velocity[2],
                })
            current_time += timedelta(hours=1)
    return snapshots
