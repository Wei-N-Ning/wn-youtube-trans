import dataclasses
import io
import json
from typing import Optional, Iterator

from gyoutube.core.timestamp import Timestamp, TimeRange
from gyoutube.core.youtube_video import YouTubeVideo


class TranscriptError(Exception):
    """"""


@dataclasses.dataclass
class TextEntry:
    id: int
    text: str
    tr: TimeRange

    @classmethod
    def from_raw(
            cls,
            entry_id: int,
            text: str,
            start: float,
            duration: float
    ) -> tuple[Optional[Exception], Optional['TextEntry']]:
        err, start_ts = Timestamp.from_raw((start, 0))
        if err is not None:
            return TranscriptError(
                f'fail to create start-ts from raw values `{start}`. Error ==> {err}'), None
        err, end_ts = Timestamp.from_raw((start, duration))
        if err is not None:
            return TranscriptError(
                f'fail to create end-ts from raw values `({start}, {duration})`. Error ==> {err}'), None
        ins = cls(id=entry_id, text=text, tr=TimeRange(start=start_ts, end=end_ts, duration=duration))
        return None, ins

    def to_dict(self) -> dict:
        return {
            'id': self.id,
            'text': self.text,
            'start': self.tr.start.to_float(),
            'duration': self.tr.duration,
        }

@dataclasses.dataclass
class Segment:
    entries: list[TextEntry]

    # to be populated by repunctor
    punctuated_text: str = ''

    # to be populated by summarizer
    summary: str = ''

    def __iter__(self):
        return iter(self.entries)

    def __len__(self):
        return len(self.entries)

    def __getitem__(self, item):
        return self.entries[item]

    def duration(self) -> float:
        if len(self) < 2:
            return 0.
        return self.entries[-1].tr.end.to_float() - self.entries[0].tr.start.to_float()

    def gen_timecode_range(self) -> tuple[str, str]:
        if len(self) < 2:
            return '', ''
        return self.entries[0].tr.start.to_timecode(), self.entries[-1].tr.end.to_timecode()

    def join_text(self, sep: str=' ') -> str:
        texts = []
        for entry in self.entries:
            text = entry.text.strip()
            if text:
                texts.append(text)
        return sep.join(texts)


@dataclasses.dataclass
class Transcript:
    entries: list[TextEntry]

    # to be populated by segmentor
    segments: list[Segment] = dataclasses.field(default_factory=list)

    # can be optional if the transcript is loaded from a file without the link to the video
    video: Optional[YouTubeVideo] = None

    title: str = ''
    safe_title: str = ''

    def __iter__(self):
        return iter(self.entries)

    def __len__(self):
        return len(self.entries)

    def __getitem__(self, item):
        return self.entries[item]

    def num_segments(self) -> int:
        return len(self.segments)

    def iter_segments(self) -> Iterator[Segment]:
        return iter(self.segments)

    def enumerate_segments(self, start: int=0) -> Iterator[tuple[int, Segment]]:
        return enumerate(self.segments, start=start)

    @classmethod
    def from_list(
            cls,
            raw_list: list[dict[str, str]],
            video: Optional[YouTubeVideo]=None
    ) -> tuple[Optional[Exception], Optional['Transcript']]:
        entries = []
        for idx, raw_dict in enumerate(raw_list, start=1):
            err, text_entry = TextEntry.from_raw(entry_id=idx, **raw_dict)
            if err is not None:
                return err, None
            entries.append(text_entry)
        return None, cls(entries=entries, video=video)

    @classmethod
    def from_file(cls, rio: io.TextIOWrapper) -> tuple[Optional[Exception], Optional['Transcript']]:
        try:
            raw_list = json.load(rio)
        except Exception as err:
            return TranscriptError(f'fail to load json from file. Error ==> {err}'), None
        return cls.from_list(raw_list)
