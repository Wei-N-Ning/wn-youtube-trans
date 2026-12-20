"""
Repunctor: restore the missing punctuation to the transcription
"""
from typing import Optional

from gyoutube.core.transcript import Segment


class Repunctor:
    def repunct(self, segment: Segment) -> tuple[Optional[Exception], str]:
        """
        Repunct can modify the given segment, adding the punctuated text
        Args:
            segment:

        Returns:
            the punctuated text
        """
        raise NotImplementedError()

    def __str__(self):
        return f'{type(self).__name__}'
