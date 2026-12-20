"""
represent a timestamp in either the start+duration or integer (seconds, as in &t=...) forms

    "start": 11.28,
    "duration": 4.559

"""
import dataclasses
from typing import Optional


class TimestampError(Exception):
    """"""

    @classmethod
    def invalid_format(cls, x) -> 'TimestampError':
        return TimestampError(f'invalid timestamp. Expect a positive integer or a pair of positive floats. Got: `{x}`')


@dataclasses.dataclass
class Timestamp:
    hour: int
    minute: int
    second: int
    millisecond: int

    def __hash__(self):
        return hash(self.to_timecode())

    def __eq__(self, other):
        return self.to_timecode() == other.to_timecode()

    @classmethod
    def from_raw(cls, x: int | tuple[float, float]) -> tuple[Optional[Exception], Optional['Timestamp']]:
        if isinstance(x, int):
            if x >= 0:
                return None, Timestamp(hour=x // 3600, minute=(x // 60) % 60, second=x % 60, millisecond=0)
        if isinstance(x, tuple) and len(x) == 2:
            start, duration = x
            if start >= 0 and duration >= 0:
                total_s = start + duration
                return None, Timestamp(
                    hour=int(total_s // 3600),
                    minute=int(total_s // 60) % 60,
                    second=int(total_s % 60),
                    millisecond=int((total_s - int(total_s)) * 1000),
                )
        return TimestampError.invalid_format(x), None

    def to_seconds(self, round_down: bool=True) -> int:
        s = self.hour * 3600 + self.minute * 60 + self.second
        if round_down:
            return s
        return s + round(self.millisecond / 1000.0)

    def to_float(self) -> float:
        return self.hour * 3600 + self.minute * 60 + self.second + self.millisecond / 1000.0

    def to_timecode(self) -> str:
        return f'{self.hour:02}:{self.minute:02}:{self.second + self.millisecond / 1000.0:02.2f}'

    def __sub__(self, other) -> float:
        """
        Return the signed delta between A - B
        Args:
            other: Timestamp

        Returns:
            float
        """
        if isinstance(other, float):
            return self.to_float() - other
        return self.to_float() - other.to_float()


@dataclasses.dataclass
class TimeRange:
    start: Timestamp
    end: Timestamp
    duration: float
