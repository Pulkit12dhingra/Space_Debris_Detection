import tempfile
import unittest
from datetime import datetime, timedelta
from pathlib import Path

from trajectory import generate_hourly_snapshots


class FakeSatellite:
    def __init__(self, marker):
        self.marker = marker

    def sgp4(self, jd, fr):
        return 0, (self.marker, 0, 0), (0, self.marker, 0)


class FakeSatrec:
    created = []

    @classmethod
    def twoline2rv(cls, line1, line2):
        satellite = FakeSatellite(len(cls.created) + 1)
        cls.created.append(satellite)
        return satellite


def fake_jday(year, month, day, hour, minute, second):
    return hour, 0


class SnapshotTests(unittest.TestCase):
    def setUp(self):
        FakeSatrec.created = []
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name) / "two.tle"
        self.path.write_text("one\nline1\nline2\ntwo\nline3\nline4\n", encoding="utf-8")
        self.start = datetime(2025, 1, 1, 0)
        self.end = datetime(2025, 1, 1, 2)

    def tearDown(self):
        self.temp.cleanup()

    def generate(self, end=None):
        return generate_hourly_snapshots(
            self.path, self.start, end or self.end,
            satrec_cls=FakeSatrec, jday_fn=fake_jday,
        )

    def test_every_tle_record_gets_full_independent_interval(self):
        snapshots = self.generate()
        self.assertEqual(len(snapshots), 6)
        self.assertEqual([s["time"] for s in snapshots], [self.start, self.start.replace(hour=1), self.start.replace(hour=2)] * 2)
        self.assertEqual([s["x"] for s in snapshots], [1, 1, 1, 2, 2, 2])

    def test_empty_interval_returns_no_snapshots(self):
        self.assertEqual(self.generate(self.start - timedelta(hours=1)), [])

    def test_incomplete_trailing_record_is_ignored(self):
        self.path.write_text("one\nline1\nline2\ntrailing\n", encoding="utf-8")
        self.assertEqual(len(self.generate()), 3)


if __name__ == "__main__":
    unittest.main()
