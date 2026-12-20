"""
segmentation is one of the key algorithms used in this project

given a list of TextEntries with timestamps, the segmentation algorithm divides them to N segments use:

- even length: every segment has at most the same number of text entries
- temporal length: every segment has at most the same duration, calculated by (end - start)
"""
from typing import Iterator, Optional

import more_itertools
from loguru import logger

from gyoutube.core.transcript import TextEntry, Segment, Transcript


class Segmentor:
    def segmentation(self, text_entries: list[TextEntry]) -> list[Segment]:
        raise NotImplementedError()

    def segment_transcript(self, tr: Transcript):
        tr.segments = self.segmentation(tr.entries)

    def __str__(self):
        return f'{type(self).__name__}({self.__dict__})'


def select_segmentor(method: str, method_option: str) -> tuple[Optional[Exception], Optional[Segmentor]]:
    logger.info(f'selecting segmentation method: {method}, option({method_option})')
    if method == 'temporal':
        if method_option:
            n, o = [int(x) for x in method_option.split(',')]
        else:
            n, o = 120, 10
        return None, TemporalSegmentor(n, o)
    elif method == 'even':
        return None, EvenSegmentor(int(method_option) if method_option else 50)
    else:
        return ValueError(f'unsupported segmentation method: {method}'), None


class EvenSegmentor(Segmentor):
    """
    Segment the text evenly, ensuring every chunk (except for the last one) contains at most <num_elements> text entries
    """

    def __init__(self, num_elements: int):
        self.n = num_elements

    def segmentation(self, text_entries: list[TextEntry]) -> list[Segment]:
        segments = []
        for xs in more_itertools.chunked(text_entries, self.n):
            segments.append(Segment(entries=xs))
        return segments


class TemporalSegmentor(Segmentor):
    """
    Segment the text every N seconds.
    I found 300 seconds a good start, which is 5 minutes.
    It consumes less than 1500 tokens meaning the request can fit in the 4096-token window (this is important if I want
    to use claude-3-5-sonnet-20240620)
    usage=Usage(input_tokens=1347, output_tokens=1118)

    Use overlapping to control the amount of overlapping text between adjacent segments.
    I found that setting the overlapping elements to 5 works well.
    This amount of overlapping is roughly equivalent to 10 s of talking in a mid-speed talk.

    Overlapping is calculated as:

    [               ]   ]
    last_segment
                    |xxx| overlapping items
                    [              ]   ]
                    new_segment
                                   |xxx| overlapping items
                                   [              ]   ]
                                   new_segment'
    """

    def __init__(self, segment_duration: int, overlapping_items: int):
        self.overlapping_items = overlapping_items
        self.segment_duration = segment_duration

    def segmentation(self, text_entries: list[TextEntry]) -> list[Segment]:
        splits = list(self.iter_splits(text_entries, self.segment_duration))
        for prev_split, next_split in more_itertools.pairwise(splits):
            self.overlap(prev_split, next_split, self.overlapping_items)
        return [Segment(entries=each_split) for each_split in splits]

    @staticmethod
    def iter_splits(transcript_list: list[TextEntry], segment_duration: float) -> Iterator[list[TextEntry]]:
        """
        Split the given list and create an iterator of type Iterator[list[TextEntry]].
        Each element yielded by this iterator is a list of TextEntry objects with their aggregated duration roughly
        equal to or less than segment_duration.

        Args:
            transcript_list: a list of unprocessed TextEntry objects
            segment_duration: to limit the aggregated duration of each split

        Returns:
            An iterator yielding list[TextEntry] objects without overlapping items
        """
        duration = 0.
        xs: list[TextEntry] = []
        for text_entry in transcript_list:
            if duration + text_entry.tr.duration > segment_duration:
                yield xs
                xs = [text_entry]
                duration = text_entry.tr.duration
            else:
                xs.append(text_entry)
                duration += text_entry.tr.duration

        # drain the remaining elements
        if xs:
            yield xs

    @staticmethod
    def overlap(prev_split: list[TextEntry], next_split: list[TextEntry], overlapping_items: int) -> int:
        """
        Modify prev_split by copying the first <overlapping_items> elements from next_split and appending them to it.

        [                ]xxx]
            prev_split
                         [xxx             ]
                             next_split
        Args:
            prev_split:
            next_split:
            overlapping_items: the number of items to
        Returns:
            the number of items appended to prev_split, may be less than <overlapping_items>

        """
        chunk = more_itertools.take(n=overlapping_items, iterable=next_split)
        prev_split.extend(chunk)
        return len(chunk)
