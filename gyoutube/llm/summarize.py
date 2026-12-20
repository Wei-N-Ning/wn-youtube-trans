"""
summarize a punctuated text
"""
from typing import Optional

from gyoutube.core.transcript import Segment


class Summarizer:
    """
    Use LLM to summarize the punctuated segment text.

    """

    def summ(self, segment: Segment) -> tuple[Optional[Exception], str]:
        """
        The summarizer modifies the given segment, populating the summary field
        Args:
            segment:

        Returns:

        """
        if not segment.punctuated_text:
            return ValueError(f'cannot summarize unprocessed raw texts. Punctuate first!'), ''
        err, s = self._do_summarize(segment)
        if err is not None:
            return err, ''
        segment.summary = s
        return err, s

    def _do_summarize(self, segment: Segment) -> tuple[Optional[Exception], str]:
        raise NotImplementedError()

    def __str__(self):
        return f'{type(self).__name__}'
