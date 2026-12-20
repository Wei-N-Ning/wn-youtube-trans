import os
import re
from typing import Optional

from loguru import logger
from googleapiclient.discovery import build
from youtube_transcript_api import YouTubeTranscriptApi

from gyoutube.core.transcript import Transcript, TextEntry
from gyoutube.core.youtube_video import YouTubeVideo


def download_transcript(
        video: YouTubeVideo,
        languages: list[str] = None
) -> tuple[Optional[Exception], Optional[Transcript]]:
    languages = languages or ['en']
    logger.info(f'constructing youtube client... language options: {languages}')
    youtube = build('youtube', 'v3', developerKey=os.getenv('GOOGLE_API_KEY'))
    logger.info('youtube client: querying youtube caption...')
    youtube.captions().list(part='snippet', videoId=video.video_id).execute()
    logger.info('YouTubeTranscriptApi: getting transcripts...')
    transcript_list = YouTubeTranscriptApi.get_transcript(video.video_id, languages=languages)
    logger.info('+ Done downloading transcripts.')
    err, transcript_ = Transcript.from_list(transcript_list, video=video)
    if err is not None:
        return err, None
    return None, transcript_


def get_video_title(video: YouTubeVideo) -> tuple[str, str]:
    youtube = build('youtube', 'v3', developerKey=os.getenv('GOOGLE_API_KEY'))
    res = youtube.videos().list(id=video.video_id, part='snippet').execute()
    video_title = res['items'][0]['snippet']['title']
    normalized_title = re.sub(r'\W+', '_', video_title)
    normalized_id = re.sub(r'\W+', '_', video.video_id)
    return video_title, normalized_title + '_' + normalized_id
