import tempfile
import unittest
from datetime import datetime, timedelta
from pathlib import Path

from trajectory import generate_hourly_snapshots


class FakeSatellite:
    def __init__(self, identifier): self.identifier = identifier
    def sgp4(self, jd, fraction):
        return 0, (self.identifier, 2, 3), (4, 5, 6)


class TrajectoryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name) / 'two.tle'
        self.path.write_text(chr(10).join(['SAT-A','line1-a','line2-a','SAT-B','line1-b','line2-b']) + chr(10))
        self.start = datetime(2025, 1, 1)
        self.end = self.start + timedelta(hours=2)

    def tearDown(self): self.temp.cleanup()

    def test_each_record_gets_full_independent_window(self):
        created = []
        def factory(a, b):
            created.append(a)
            return FakeSatellite(len(created))
        result = generate_hourly_snapshots(self.path, self.start, self.end,
            factory, lambda *args: (0, 0))
        self.assertEqual(len(result), 6)
        self.assertEqual([x['x'] for x in result], [1, 1, 1, 2, 2, 2])
        self.assertEqual(result[0]['time'], self.start)
        self.assertEqual(result[3]['time'], self.start)

    def test_empty_interval_returns_no_snapshots(self):
        result = generate_hourly_snapshots(self.path, self.end,
            self.start, lambda *_: FakeSatellite(1), lambda *args: (0, 0))
        self.assertEqual(result, [])

    def test_incomplete_trailing_record_is_ignored(self):
        with self.path.open('a') as file: file.write('TRAILING' + chr(10))
        result = generate_hourly_snapshots(self.path, self.start,
            self.start, lambda *_: FakeSatellite(1), lambda *args: (0, 0))
        self.assertEqual(len(result), 2)


if __name__ == '__main__': unittest.main()
