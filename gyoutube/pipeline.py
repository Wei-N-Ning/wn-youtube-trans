from loguru import logger

from gyoutube.core.segmentations import Segmentor
from gyoutube.core.youtube_video import YouTubeVideo
from gyoutube.formatting.markdown_formatter import MarkdownFormatter
from gyoutube.llm.repunct import Repunctor
from gyoutube.llm.summarize import Summarizer
from gyoutube.transcript_io import download_transcript, get_video_title


def video_transcriber(
        youtube_video_id: str,
        segmentor: Segmentor,
        repunctor: Repunctor,
        summarizer: Summarizer,
) -> str:
    logger.info(f'downloading the original transcription. YouTube video id: {youtube_video_id}')
    video = YouTubeVideo.from_id(youtube_video_id)
    err, transcript_ = download_transcript(video)
    if err is not None:
        logger.critical(err)
        return ''
    title, safe_title = get_video_title(video)
    transcript_.title = title
    transcript_.safe_title = safe_title

    logger.info(f'segmenting the original transcription...')
    segmentor.segment_transcript(transcript_)
    logger.info(f'segmented to {transcript_.num_segments()} segments.')
    for idx, segment in transcript_.enumerate_segments(start=1):
        logger.info(f'processing segment {idx}/{transcript_.num_segments()}...')
        err, _ = repunctor.repunct(segment)
        if err is not None:
            logger.critical(err)
            return ''
        err, _ = summarizer.summ(segment)
        if err is not None:
            logger.critical(err)
            return ''
        logger.info(f'done processing segment')

    formatter = MarkdownFormatter()
    err, renderable = formatter.format(transcript_)
    if err:
        logger.critical(err)
        return ''

    logger.info('+ Done restoring punctuation.')
    return renderable.render()
