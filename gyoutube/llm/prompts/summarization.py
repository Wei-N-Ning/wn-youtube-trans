user = """You are a text-processing program. You must summarize the input text and extract 5 keywords. 
Your output should be in this format:

summary: {{your summary of the input text}}

keywords: {{keyword1, keyword2, keyword3, keyword4, keyword5}}

Here is the input text below:

<input>
{text}
</input>
"""


def get_user(text: str) -> str:
    return user.format(text=text)
