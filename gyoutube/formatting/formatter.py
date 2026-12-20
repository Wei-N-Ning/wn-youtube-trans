"""
concerns how to format the transcript after segmentation, repunctuation, and segment-wise summarization
"""
from typing import Optional

from gyoutube.core.transcript import Transcript


class Renderable:

    def render(self) -> str:
        raise NotImplementedError()


class Formatter:

    def format(self, tr: Transcript) -> tuple[Optional[Exception], Optional[Renderable]]:
        raise NotImplementedError()
