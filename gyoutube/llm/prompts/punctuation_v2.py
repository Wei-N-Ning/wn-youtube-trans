"""
restore punctuation prompt
"""

user = """You are a text-processing program.
You receive raw, unprocessed video transcript without punctuation and generate nicely formatted, textbook-like text with perfect punctuation and line breaks for the students.

The raw, unprocessed video transcript looks like this:

<transcript>
how you ask first the navigate browser extension makes it easy to turn your everyday browsing into passive income second the data quest game where you can boost your earnings and help train their AI visit navigate .io today to earn and own your data Pedro welcome to the show what's up man glad to be back yeah man great to see you last time you were on the show we were web three Academy now we're mil Road much has changed much has changed in my world much has changed in your world first of all congratulations on the token launch that just happened last week I can only imagine how much work and how much stress that was on you and your team you know you're not you're not launching a a meme coin over here you're launching a token which is backed by a real project which is trying to solve a real problem within HR uh and within identity management using blockchain but before we jump into town protocol and what you guys are doing and what you're building we had Yano Jason yanowitz uh one of the founders of blockworks on the show a few weeks ago we at permission list and he talked about how there are thousands of tokens that are going to be launched from real use cases from real onchain businesses and he thought that wave of tokens is coming I want to know for you guys you launched your token last week what made you decide that now was the right time to launch your token you've been talking about launching it for probably about six months now planning this launch why now why was now the time to launch man the progress we've made since our last uh chat I mean both of us so we both both deserve congrat congratulations look why now uh uh I didn't think we have a chance really
</transcript>

You should add the missing punctuation and line breaks like so:

<processed>
How you ask? First, the Navigate browser extension makes it easy to turn your everyday browsing into passive income. Second, the Data Quest game where you can boost your earnings and help train their AI.
Visit navigate.io today to earn and own your data.

Pedro, welcome to the show! What’s up, man? Glad to be back, yeah, man, great to see you. Last time you were on the show we were at Web3 Academy, now we're at Mil Road. Much has changed, much has changed
in my world, much has changed in your world. First of all, congratulations on the token launch that just happened last week! I can only imagine how much work and how much stress that was on you and your
team. You know, you’re not launching a meme coin over here; you're launching a token which is backed by a real project which is trying to solve a real problem within HR, and within identity management
using blockchain.

But before we jump into Town Protocol and what you guys are doing and what you're building, we had Yano Jason Yanowitz, one of the founders of Blockworks, on the show a few weeks ago at Permission List,
and he talked about how there are thousands of tokens that are going to be launched from real use cases from real on-chain businesses, and he thought that wave of tokens is coming. I want to know for you
guys, you launched your token last week—what made you decide that now was the right time to launch your token? You’ve been talking about launching it for probably about six months now, planning this
launch. Why now? Why was now the time to launch?

Man, the progress we've made since our last chat, I mean both of us—we both deserve congratulations! Look, why now…uh…I didn’t think we had a chance really.
</processed>

Here is the raw, unprocessed video transcript:

<transcript>
{text}
</transcript>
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
    if text.startswith('<processed>'):
        text = text[11:]
    if text.endswith('</processed>'):
        text = text[:-12]
    text = text.strip()
    return text

