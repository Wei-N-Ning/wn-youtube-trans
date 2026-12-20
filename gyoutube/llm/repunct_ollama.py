"""
Require ollama server running in the background and serving requests

Create a set of repunctors each powered by an ollama-hosted model

"""
import json
from typing import Optional

import requests

from gyoutube.core.transcript import Segment
from gyoutube.llm.prompts import punctuation_v3
from gyoutube.llm.repunct import Repunctor


class OllamaError(Exception):
    """"""


class RepunctOllama(Repunctor):
    """
    Require the ollama model name
    """

    def __init__(self, model: str):
        self.model = model

    def __str__(self):
        return f'{type(self).__name__}({self.model})'

    def _repunct(self, segment: Segment) -> tuple[Optional[Exception], str]:
        messages = [
            {"role": "user", "content": punctuation_v3.get_user(segment.join_text())}
        ]
        data = {
            "model": self.model,
            "messages": messages,
            "stream": False,
            "options": {
                "temperature": 0.01
            }
        }
        try:
            resp = requests.post('http://localhost:11434/api/chat', data=json.dumps(data))
        except Exception as err:
            return OllamaError(f'failed to post to Ollama api endpoint. Error ==> {err}'), ''
        if resp.status_code != 200:
            return OllamaError(f'response status is not Ok. Text: {resp.text}'), ''

        try:
            d = json.loads(resp.text)
            response_text = d["message"]["content"]
        except Exception as err:
            return OllamaError(f'failed to decode response text. Error ==> {err}'), ''
        cleaned = punctuation_v3.cleanup(response_text)
        return None, cleaned



    def repunct(self, segment: Segment) -> tuple[Optional[Exception], str]:
        """
        To restore the missing punctuation from the original transcription segment

        Args:
            segment: to be generated from one of the Segmentors

        Returns:
            the transcription text with punctuation and optimal format for reading
        """
        err, text = self._repunct(segment)
        if err is not None:
            return err, ''
        segment.punctuated_text = text
        return None, text
