import io
import sys

import click
from loguru import logger

from gyoutube import pipeline
from gyoutube.core import segmentations
from gyoutube.llm_control import select_repunctor_by_model, select_summarizer_by_model


@click.command('run')
@click.argument('youtube-video-id', type=click.STRING)
@click.argument('method', type=click.Choice(['temporal', 'even']))
@click.argument('model', type=click.STRING)
@click.option('-m', '--method-option', type=click.STRING, help='segmentation method option string')
@click.option('-o', '--output-file', type=click.File('w', encoding='utf-8'), default=sys.stdout)
def video_transcription_pipe_v1(youtube_video_id: str, method: str, model: str, method_option: str,
                                output_file: io.TextIOWrapper):
    """
    (cmd pipeline mode)
    Download the original transcript of a video, segment it, and then let the LLM restore the missing punctuation
    in the transcription segments.

    Once done, glue the resulting texts together with timestamps and write it to the output file.

    The goal is to produce textbook-like transcription from video lectures, interviews, talks, and tutorials.

    YOUTUBE_VIDEO_ID: a YouTube video id copied from its url.

    METHOD: the segmentation method to split the original transcription into multiple segmentations.
    This is to avoid overwhelming the llm with too many unstructured jsonlines.

    MODEL: name of the model to back the repunctuation process (example: claude, llama37b)

    --method-option: the option string for each segmentation method. Implementation-dependent.

    --output-file: the relative or full path of the output file. The output file is written is utf-8.
    """
    logger.info('==== starting pipeline v1 ====')
    error, repunctor = select_repunctor_by_model(model)
    if error is not None:
        logger.critical(error)
        return
    error, segmentor = segmentations.select_segmentor(method, method_option)
    if error is not None:
        logger.critical(error)
        return
    error, summarizer = select_summarizer_by_model(model)
    if error is not None:
        logger.critical(error)
        return
    text = pipeline.video_transcriber(youtube_video_id, segmentor, repunctor, summarizer)
    if text:
        output_file.write(text)
        logger.info('pipeline v1 is done')
