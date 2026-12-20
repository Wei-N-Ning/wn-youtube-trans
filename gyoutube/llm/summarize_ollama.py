import json
from collections import deque
from typing import Optional

import requests

from gyoutube.core.transcript import Segment
from gyoutube.llm.prompts import summ_v2
from gyoutube.llm.summarize import Summarizer


class SummarizerOllamaError(Exception):
    """"""


class SummarizerOllama(Summarizer):

    def __init__(self, model: str):
        self.model = model
        self._previous_summaries: deque = deque(maxlen=6)

    def __str__(self):
        return f'{type(self).__name__}({self.model})'

    def _do_summarize(self, segment: Segment) -> tuple[Optional[Exception], str]:
        prev = ''
        if self._previous_summaries:
            prev = '\n\n'.join(self._previous_summaries)
        user_text = summ_v2.get_user(segment.punctuated_text, prev=prev)
        data = {
            "model": self.model,
            "messages": [{"role": "user", "content": user_text}],
            "stream": False,
            "options": {
                "temperature": 0.01
            }
        }
        try:
            resp = requests.post('http://localhost:11434/api/chat', data=json.dumps(data))
        except Exception as err:
            return SummarizerOllamaError(f'failed to pose to ollama api endpoint. Error => {err}'), ''
        if resp.status_code != 200:
            return SummarizerOllamaError(f'response status is not 200. Text: {resp.text}'), ''

        try:
            d = json.loads(resp.text)
            text = d["message"]["content"]
        except Exception as err:
            return SummarizerOllamaError(f'failed to decode response text. Error => {err}'), ''
        text = summ_v2.cleanup(text)
        self._previous_summaries.append(text)
        return None, text
