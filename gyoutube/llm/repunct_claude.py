"""
Restore the missing punctuation from the original transcription segment

Example:
poetry run python gyoutube/main.py repunct temporal gyoutube/references/94_minutes_pyO3_talk_UmL_CA-v3O8.json -o 600,10

Notes:

Model comparison
    Claude               3.5 Sonnet	   Claude 3 Opus
    Comparative latency	    Fast	   Moderately fast
    Context window	        200K	    200K
    Max output	           4096 tokens	4096 tokens
    Cost (Input / Output per MTok )
                        $3.00 / $15.00	$15.00 / $75.00

"""

import os
from typing import Optional

import anthropic

from gyoutube.core.transcript import Segment
from gyoutube.llm.prompts import restore_punctuation
from gyoutube.llm.repunct import Repunctor


class ClaudeError(Exception):
    """"""


class RepunctClaude(Repunctor):

    def repunct(self, segment: Segment) -> tuple[Optional[Exception], str]:
        """
        Use claude 3 model to restore the missing punctuation from the original transcription segment

        Args:
            segment: to be generated from one of the Segmentors

        Returns:
            the transcription text with punctuation and optimal format for reading
        """
        try:
            client = anthropic.Anthropic(api_key=os.environ['ANTHROPIC_API_KEY'])
        except Exception as err:
            return ClaudeError(f'cannot create Anthropic client. Error ==> {err}'), ''
        try:
            response = client.messages.create(
                model="claude-3-5-sonnet-20240620",
                max_tokens=4096,
                system=restore_punctuation.get_system(),
                messages=[
                    {"role": "user", "content": restore_punctuation.get_user(segment.join_text())}
                ]
            )
            return response.content[0].text
        except Exception as err:
            return ClaudeError(f'failed to get response from Claude. Error ==> {err}'), ''
