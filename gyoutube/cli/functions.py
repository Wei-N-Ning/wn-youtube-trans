import io
import json
import sys
import typing

import click
from loguru import logger

from gyoutube.core import segmentations, transcript
from gyoutube import transcript_io
from gyoutube.core.youtube_video import YouTubeVideo
from gyoutube.formatting.text_formatter import TextFormatter
from gyoutube.llm_control import select_repunctor_by_model, select_summarizer_by_model


@click.command('raw')
@click.argument('youtube-video-id', type=click.STRING)
@click.option('-o', '--output-file', type=click.File('w', encoding='utf-8'), default=sys.stdout)
@click.option('-e', '--extracted-text', type=click.File('w', encoding='utf-8'), default=sys.stdout)
@click.option('-l', '--language', type=click.STRING, default='en')
def download_transcript(
        youtube_video_id: str,
        output_file: io.TextIOWrapper,
        extracted_text: typing.Optional[io.TextIOWrapper],
        language: str = 'en',
) -> None:
    """
    Download the raw, unprocessed transcript of a YouTube video.
    """
    video = YouTubeVideo.from_id(youtube_video_id)
    download_error, transcript_ = transcript_io.download_transcript(video, languages=[language])
    if download_error is not None:
        logger.critical(download_error)
        return

    raw_title, safe_title = transcript_io.get_video_title(video)
    transcript_.title = raw_title
    transcript_.safe_title = safe_title
    logger.info(f'video title: {raw_title}')

    json.dump(
        [text_entry.to_dict() for text_entry in transcript_],
        output_file,
        indent=2
    )
    if extracted_text is not None:
        logger.info('extracting text from the text entries...')
        extracted_text.write(' '.join(text_entry.text for text_entry in transcript_))
        logger.info('+ Done extracting text. Written to file.')


@click.command('seg')
@click.argument('method', type=click.Choice(['temporal', 'even']))
@click.argument('transcript-file', type=click.File('r'))
@click.option('-m', '--method-option', type=click.STRING,
              help='case-dependent; it is normally a comma-separate list of values without space')
def segmentation(method: str, transcript_file: io.TextIOWrapper, method_option: str) -> None:
    """
    Run segmentation on a raw transcript of a YouTube video.

    """
    error, t_list = transcript.Transcript.from_file(transcript_file)
    if error:
        logger.critical(error)
        return
    error, segmentor = segmentations.select_segmentor(method, method_option)
    if error is not None:
        logger.critical(error)
        return
    segments = segmentor.segmentation(t_list.entries)
    for segment in segments:
        print(segment.join_text(), '\n')


@click.command('repunct')
@click.argument('method', type=click.Choice(['temporal', 'even']))
@click.argument('transcript-file', type=click.File('r'))
@click.argument('model', type=click.STRING)
@click.option('-m', '--method-option', type=click.STRING,
              help='case-dependent; it is normally a comma-separate list of values without space')
@click.option('-n', '--num-of-segments', type=click.INT, default=0,
              help='number of segments to process. Default to 0 meaning all. Set it to a lower number for quick test')
def repunctuation(
        method: str,
        transcript_file: io.TextIOWrapper,
        model: str,
        method_option: str,
        num_of_segments: int,
) -> None:
    """
    Run segmentation then restore the punctuation from each segment of the raw transcript of a YouTube video.

    Print the resulting texts to stdout.

    Use this method to test the LLM.
    """
    error, transcript_ = transcript.Transcript.from_file(transcript_file)
    if error:
        logger.critical(error)
        return
    error, segmentor = segmentations.select_segmentor(method, method_option)
    if error is not None:
        logger.critical(error)
        return
    segmentor.segment_transcript(transcript_)
    error, repunctor = select_repunctor_by_model(model)
    if error is not None:
        logger.critical(error)
        return
    error, summ = select_summarizer_by_model(model)
    if error is not None:
        logger.critical(error)
        return
    if num_of_segments > 0:
        segments = transcript_.segments[:num_of_segments]
    else:
        segments = transcript_.segments
    formatter = TextFormatter()
    for segment in segments:
        err, result = repunctor.repunct(segment)
        if err is not None:
            logger.critical(err)
            return
        err, s = summ.summ(segment)
        if err is not None:
            logger.critical(err)
            return
        s = formatter.format_segment(segment)
        print(s, '\n')


@click.group('func')
def functions():
    """
    to execute individual functions such as download_transcript, segmentation, repunctuation.
    """
    pass


def init_functions():
    functions.add_command(download_transcript)
    functions.add_command(segmentation)
    functions.add_command(repunctuation)
