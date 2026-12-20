"""
representing the video and its underlying data
"""

import dataclasses
import re
from typing import Optional

from gyoutube.core.timestamp import Timestamp


class YouTubeVideoError(Exception):
    """"""


@dataclasses.dataclass
class YouTubeVideo:
    """
    represent a YouTube video

    uniquely identified by its video id

    """

    video_id: str

    # the base video url without any parameters
    video_url: str

    @classmethod
    def from_id(cls, video_id: str) -> 'YouTubeVideo':
        return cls(video_id=video_id, video_url=f'https://www.youtube.com/watch?v={video_id}')

    @classmethod
    def from_string(cls, s: str) -> tuple[Optional[Exception], Optional['YouTubeVideo']]:
        """
        parse a url that looks like:
            www.youtube.com/watch?v=Xj0pLDZeQTA&...
            or
            youtu.be/Xj0pLDZeQTA?...
        """
        if match := re.search(r'youtube\.com/watch\?v=([^=&]+)', s):
            video_url = match.group(0)
            video_id = match.group(1)
            return None, cls(video_id=video_id, video_url=f'https://www.{video_url}')
        if match := re.search(r'youtu\.be/([^=&?]+)', s):
            video_id = match.group(1)
            return None, cls(video_id=video_id, video_url=f'https://www.youtube.com/watch?v={video_id}')
        return YouTubeVideoError(f'fail to parse string. Expect youtube.com/watch?v=... or youtu.be/...'), None

    def format_url(self, start_ts: Optional[Timestamp]) -> str:
        """
        To return the video url with an optional start timestamp (&t=...)
        Args:
            start_ts: optional

        Returns:
            str
        """
        if start_ts:
            return f'{self.video_url}&t={start_ts.to_seconds()}'
        return self.video_url
