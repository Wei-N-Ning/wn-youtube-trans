"""
restore punctuation prompt
"""

user = """As a professional editor, your task is to enhance the readability of the provided <raw_video_transcript>.

The transcript lacks punctuation and line breaks, making it difficult to read. Your goal is to:

- Add appropriate punctuation marks (periods, commas, question marks, etc.) where necessary.
- Insert line breaks and paragraphs to logically structure the text.
- Ensure the text flows naturally and is easy to read.
- Maintain the original content and meaning without adding or removing any information.
- Aim for textbook-like quality and formatting in the final text.

Provide only the punctuated and formatted text without any additional comments, explanations, or greetings.

<raw_video_transcript>
{text}
</raw_video_transcript>
"""


def get_user(text: str) -> str:
    return user.format(text=text)


def cleanup(text: str) -> str:
    """
    To clean up the response from Ollama.
    Sometimes there are unwanted header and footer and the proc words.
    Args:
        text:

    Returns:

    """
    text = text.strip()
    return text
