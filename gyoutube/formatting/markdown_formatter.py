from typing import Optional

from gyoutube.core.transcript import Transcript, Segment
from gyoutube.core.youtube_video import YouTubeVideo
from gyoutube.formatting.formatter import Formatter, Renderable


class Markdown(Renderable):

    def __init__(self, line_sep: str = '\n\n'):
        self.sections: list[str] = []
        self.line_sep = line_sep

    def render(self) -> str:
        return self.line_sep.join(self.sections)


class MarkdownFormatter(Formatter):
    """
    Format the transcript object in plain text
    """

    def format_title(self, tr: Transcript) -> str:
        s = f'# {tr.title}' if tr.title else '# Unknown Title'
        if tr.video:
            s = f'{s}\n\n[Link to the video]({tr.video.video_url})'
        return s

    def format_header(self, segment: Segment, video: Optional[YouTubeVideo] = None) -> str:
        if not len(segment):
            return ''
        tc_start, tc_end = segment.gen_timecode_range()
        s = f'## {tc_start} - {tc_end}'
        if video:
            ts = segment.entries[0].tr.start
            url_at_time = video.format_url(ts)
            s = f'## [{tc_start} - {tc_end}]({url_at_time})'
        return s

    def format_body(self, segment: Segment, video: Optional[YouTubeVideo] = None) -> str:
        """
        How to add collapsible section in MD:
        https://docs.github.com/en/get-started/writing-on-github/working-with-advanced-formatting/organizing-information-with-collapsed-sections
        https://www.emmanuelgautier.com/blog/markdown-collapsible-section
        https://gist.github.com/pierrejoubert73/902cc94d79424356a8d20be2b382e1ab

        Note, the tag name <details> and <summary> are reserved; Do not use other tags!

        Args:
            segment:
            video:

        Returns:

        """
        return f'''
### Summary

{segment.summary}

### Transcript

<details>
<summary>Click to expand</summary>

{segment.punctuated_text}

</details>
        '''.strip()

    def format_footer(self, segment: Segment, video: Optional[YouTubeVideo] = None) -> str:
        return ''

    def format_segment(self, segment: Segment, video: Optional[YouTubeVideo] = None) -> str:
        texts = []
        if s := self.format_header(segment, video):
            texts.append(s)
        if s := self.format_body(segment, video):
            texts.append(s)
        if s := self.format_footer(segment, video):
            texts.append(s)
        return '\n\n'.join(texts)

    def format(self, tr: Transcript) -> tuple[Optional[Exception], Optional[Renderable]]:
        renderable = Markdown()
        renderable.sections.append(self.format_title(tr))
        for segment in tr.iter_segments():
            renderable.sections.append(self.format_segment(segment, video=tr.video))
        return None, renderable
