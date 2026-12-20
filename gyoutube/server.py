"""
A simple http server running in the internal network
"""
import os

from flask import Flask, request, jsonify, render_template_string

from loguru import logger

from gyoutube.core import segmentations
from gyoutube import transcript_io
from gyoutube.core.youtube_video import YouTubeVideo
from gyoutube.formatting.markdown_formatter import MarkdownFormatter
from gyoutube.frontend import all_in_one
from gyoutube.llm_control import select_repunctor_by_model, select_summarizer_by_model

app = Flask(__name__)


@app.route('/')
def index():
    return render_template_string(all_in_one.HTML)


@app.route('/submit', methods=['POST'])
def submit():
    data = request.json
    logger.info(data)

    youtube_video_url = data.get('youtube-video-url')
    model_name = data.get('model-name') or 'gemma2:9b'
    temporal_segmentation_option = data.get('temporal-segmentation-option') or '180,6'

    if not youtube_video_url:
        logger.critical('missing youtube video url!')
        return jsonify({"error": "youtube-video-url is required"}), 400

    err, youtube_video = YouTubeVideo.from_string(youtube_video_url)
    if err:
        return jsonify({"error": f"cannot extract video id from url: ({youtube_video_url}). Error: {err}"}), 400

    fail_to_select, segmentor = segmentations.select_segmentor('temporal', temporal_segmentation_option)
    if fail_to_select is not None:
        return jsonify({"error": f"cannot select segmentor. Error: {fail_to_select}"}), 400

    err, repunctor = select_repunctor_by_model(model_name)
    if err is not None:
        logger.error(f"cannot select repunctor model. Error: {err}")
        return jsonify({"error": f"cannot select repunctor model. Error: {err}"}), 400

    err, summarizer = select_summarizer_by_model(model_name)
    if err is not None:
        logger.error(f"cannot select summarizer model. Error: {err}")
        return jsonify({"error": f"cannot select summarizer model. Error: {err}"}), 400

    def generate_progress():
        yield (f'data: start processing video: {youtube_video_url}, segmentor: {segmentor}, '
               f'option: {temporal_segmentation_option}, repunctor: {repunctor}\n')

        download_error, raw_transcript = transcript_io.download_transcript(youtube_video)
        if download_error is not None:
            raise download_error

        raw_title, safe_title = transcript_io.get_video_title(youtube_video)
        raw_transcript.title = raw_title
        raw_transcript.safe_title = safe_title
        yield f'data: downloaded transcript, size: {len(raw_transcript)}, title: {raw_title}\n'

        segmentor.segment_transcript(raw_transcript)
        yield f'data: segmented transcript, num segments: {raw_transcript.num_segments()}\n'

        for idx, segment in raw_transcript.enumerate_segments(start=1):
            yield f'data: repunct + summarize segment {idx}/{raw_transcript.num_segments()}...\n'
            repunct_error, _ = repunctor.repunct(segment)
            if repunct_error is not None:
                raise repunct_error
            summ_error, _ = summarizer.summ(segment)
            if summ_error is not None:
                raise summ_error

        yield f'data: formatting and writing to file...\n'

        output_dir = os.environ.get('OUTPUT_DIR').strip() or 'tmp'
        out_file = '/'.join([output_dir, f'{safe_title}.md'])
        formatter = MarkdownFormatter()
        error, renderable = formatter.format(raw_transcript)
        if error:
            raise error

        with open(out_file, 'w', encoding='utf-8') as writer:
            writer.write(renderable.render())

        yield f'data: written to file on server: {out_file}\n'

    try:
        return app.response_class(generate_progress(), mimetype='text/event-stream')
    except Exception as err:
        return jsonify({"error": f"fatal error in progress. Error: {err}"}), 400


def debug_main():
    app.run(host='0.0.0.0', port=25999, debug=True)
