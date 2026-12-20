from typing import Iterable

user_with_prev = """As a professional writer, summarize the following <section_of_the_transcript> in a professional tone.

Your goals are:

- Ensure that all important concepts from the original text are captured.
- Use the provided <previous_summaries> (up to six summaries) to maintain context and continuity.
- Provide only the summary without any introductory or concluding phrases.
- Avoid greetings or additional commentary; focus solely on a concise and clear summary.

<previous_summaries>
{prev}
</previous_summaries>

<section_of_the_transcript>
{text}
</section_of_the_transcript>
"""

def get_user(text: str, prev: str='') -> str:
    return user_with_prev.format(text=text, prev=prev)

def cleanup(text: str) -> str:
    text = text.strip()
    return text
