import unittest

from gyoutube.core.timestamp import Timestamp


class TestTimestamp(unittest.TestCase):

    def test_create_from_pair_of_floats(self):
        for tu, timecode, seconds in [
            ((4756.28, 0), '01:19:16.28', 4756),
            ((4756.28, 0.500), '01:19:16.78', 4756),
        ]:
            err, ts = Timestamp.from_raw(tu)
            self.assertFalse(err)
            self.assertEqual(timecode, ts.to_timecode())
            self.assertEqual(seconds, ts.to_seconds())
