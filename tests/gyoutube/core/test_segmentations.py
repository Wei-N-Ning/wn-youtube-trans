import random
import unittest

from gyoutube.core.segmentations import EvenSegmentor, TemporalSegmentor
from gyoutube.core.transcript import TextEntry


def create_entries_from_numbers(start: float, ns: list[float]) -> list[TextEntry]:
    """
    A test helper to create entry objects using the given list of floats.

    Each float is the duration in seconds, meaning that given ns[n], it represents a TextEntry at [n-1].
    The start of this TextEntry is start + ns[0] + ns[1] + ... ns[n-1], the duration is ns[n].
    """

    xs = []
    for idx, n in enumerate(ns, start=1):
        new_start = start + n
        err, te = TextEntry.from_raw(idx, '', start, n)
        if err is not None:
            raise err
        xs.append(te)
        start = new_start
    return xs


class TestEvenSegmentation(unittest.TestCase):

    def setUp(self):
        self.seg = EvenSegmentor(5)

    def test_empty_list(self):
        segments = self.seg.segmentation([])
        self.assertFalse(segments)

    def test_insufficient_entries(self):
        xs = create_entries_from_numbers(1.0, [1.0, 2.0, 3.0])
        segments = self.seg.segmentation(xs)
        self.assertEqual(1, len(segments))
        self.assertEqual(xs, segments[0].entries)

    def test_even_split(self):
        xs = create_entries_from_numbers(1.0, [1.0] * 18)
        segments = self.seg.segmentation(xs)
        self.assertEqual(4, len(segments))

        # 5, 5, 5, 3
        self.assertEqual(3, len(segments[-1]))


class TestTemporalSegmentation(unittest.TestCase):

    def test_expect_fair_splits(self):
        for _ in range(100):
            xs = create_entries_from_numbers(1.0, [1.5 + random.random() * 5 for _ in range(1001)])
            splits = list(TemporalSegmentor.iter_splits(xs, 60.0))
            for each_split in splits:
                duration: float = sum(x.tr.duration for x in each_split)
                self.assertLessEqual(round(duration, 3), 60.000)

            # most important: no text entries are left - the total entries must be identical
            self.assertEqual(len(xs), sum(len(each_split) for each_split in splits))

    def test_overlapping_items(self):
        prev_ = create_entries_from_numbers(1.0, [1] * 10)
        next_ = create_entries_from_numbers(1.0, [2] * 10)
        x = TemporalSegmentor.overlap(prev_, next_, 3)
        self.assertEqual(3, x)
        self.assertEqual(10 + 3, len(prev_))
        self.assertEqual(2, prev_[-1].tr.duration)
        self.assertEqual(2, prev_[-2].tr.duration)
        self.assertEqual(2, prev_[-3].tr.duration)
        self.assertEqual(1, prev_[-4].tr.duration)

    def test_no_overlapping_expect_fair_segments(self):
        """
        this test essentially runs the same code path as text_expect_fair_splits, but use the segment object to verify
        the duration
        """
        seg = TemporalSegmentor(60, 0)
        for _ in range(100):
            xs = create_entries_from_numbers(1.0, [1.5 + random.random() * 5 for _ in range(1001)])
            segments = seg.segmentation(xs)
            for segment in segments:
                self.assertLessEqual(round(segment.duration(), 3), 60.000)

            # check the total entry count too
            self.assertEqual(len(xs), sum(len(segment) for segment in segments))

    def test_even_duration_expect_overlapping(self):
        """
        make a simpler case: all the text entries have the same duration, then expect the overlapping items are
        appended to each segment
        """
        seg = TemporalSegmentor(60, 5)
        xs = create_entries_from_numbers(1.0, [2] * 1001)
        segments = seg.segmentation(xs)

        # all the segments except the last one should have 30 (60s / 2s = 30) + 5 (overlapping) elements
        for segment in segments[: -1]:
            self.assertEqual(30 + 5, len(segment))

        # the last one should have whatever left
        self.assertEqual(1001 % 30, len(segments[-1]))
