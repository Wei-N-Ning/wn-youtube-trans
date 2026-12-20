# gyoutube

> **Archived.** This is a retrospective, kept for educational purposes only. The code is not production-ready, is not maintained, and may not run as-is.

gyoutube turns a long YouTube talk or lecture into a document you can skim. The document has a summary for every few minutes of video, a clickable timestamp that jumps to that moment, and a properly punctuated transcript underneath. It was built to run entirely on local LLMs (via [Ollama](https://ollama.com)) so that it costs nothing to use. In the Unix spirit, it does one thing well.

## Why it exists

YouTube's subtitles are a stream of short, unpunctuated captions, so a 90-minute talk becomes a wall of lowercase text. Hosted LLMs could clean this up, but:

- **Output limits.** Restoring punctuation produces about as many tokens as it reads. Claude 3.5 Sonnet, for example, capped output at 4,096 tokens, far less than a long talk needs.
- **Drift.** Small local models lose track and hallucinate when given a lot of unstructured text at once.

The answer was divide and conquer. The bet was that speech has weak long-range dependencies, so a few minutes of a talk can be understood on its own, as long as segment boundaries don't cut sentences in half and the model knows roughly what came before.

## Pipeline

```
 YouTube URL/ID
      │
      ▼
 1. Fetch      caption cues [{text, start, duration}, ...] + video title
      │
      ▼
 2. Segment    group cues into ~N-second segments, with overlapping edges
      │
      ▼
 3. For each segment, in order:
      a. Repunctuate   raw cue text            → readable paragraphs
      b. Summarize     punctuated text
                       + last 6 summaries      → section summary
      │
      ▼
 4. Format     Markdown: one timestamped, deep-linked section per segment
```

`gyoutube/pipeline.py` wires these steps together. Each stage sits behind a small interface (`Segmentor`, `Repunctor`, `Summarizer`, `Formatter`), so you can mix and match segmentation methods and models.

### 1. Fetching the transcript

`gyoutube/transcript_io.py`

- `YouTubeVideo.from_string` pulls the video ID out of `youtube.com/watch?v=…` or `youtu.be/…` URLs.
- [`youtube-transcript-api`](https://github.com/jdepoix/youtube-transcript-api) downloads the English caption track. It needs no API key and returns cues like this:

  ```json
  { "text": "picking on an amazing product for", "start": 0.0, "duration": 4.2 }
  ```

- The YouTube Data API v3 (`videos.list`) supplies the video title. This call needs `GOOGLE_API_KEY`.
- Each cue becomes a `TextEntry` with a `TimeRange`, and the full list becomes a `Transcript` (`gyoutube/core/transcript.py`).

### 2. Segmentation with contextual continuity

`gyoutube/core/segmentations.py`

There are two segmentors:

| Segmentor | Option | Behaviour |
|---|---|---|
| `EvenSegmentor` | `-m 50` | Fixed number of cues per segment. A baseline. |
| `TemporalSegmentor` | `-m 180,10` | Packs cues greedily until their summed `duration` would exceed 180 s, then copies the next segment's first 10 cues onto the end of the current one. |

Continuity is preserved at two levels:

**Text level: overlapping edges.** A sentence that straddles a boundary still arrives whole in the earlier segment, so the model can punctuate it correctly:

```
segment i     [=====================]xxx]
segment i+1                         [xxx=====================]yyy]
segment i+2                                                  [yyy====...
```

The cost is that the overlapping cues appear twice in the final transcript, once at the end of segment *i* and again at the start of segment *i+1*.

**Meaning level: rolling summary context.** The summarizer keeps its last 6 outputs (`deque(maxlen=6)`) and passes them to the next call as `<previous_summaries>`. That way, segment 12's summary can refer back to an idea introduced in segment 9. It also forces segments to be processed in order.

The author's recommended setting was `temporal 180,10`. The CLI defaults to `120,10` and the web UI to `180,6`.

### 3. Segment-wise LLM processing

`gyoutube/llm/`, with prompts in `gyoutube/llm/prompts/`

Each segment goes through two LLM calls:

1. **Repunctuate** (`Repunctor`, prompt `punctuation_v3`). The cue texts are joined and wrapped in `<raw_video_transcript>`. The model is asked to act as an editor: add punctuation and paragraphs, keep the content unchanged, and return only the text. The result goes in `segment.punctuated_text`.
2. **Summarize** (`Summarizer`, prompt `summ_v2`). The model summarizes the *punctuated* text with the previous summaries as context. The summarizer refuses to run on raw text. The result goes in `segment.summary`.

Both calls go to Ollama's `POST localhost:11434/api/chat` with `stream: false` and `temperature: 0.01`. The task is editing, not creative writing, so near-deterministic output is what you want. `gyoutube/llm_control.py` picks the backend from the model name, for example `gemma*`, `phi3*`, `mistral` or `deepseek*`.

The prompts went through three versions. v1 handed the model raw JSON cues and asked it to extract the text, which wasted tokens. v2 relied on a single long worked example. v3 joins the text in code and gives short, XML-delimited instructions.

### 4. Timestamped output

`gyoutube/formatting/markdown_formatter.py`

Each segment becomes one section. The heading shows the segment's time range and links to the video at the segment's first cue (`&t=<seconds>`). The summary is visible, and the full transcript is folded inside `<details>`, because the author needed it only about 10% of the time.

```markdown
# <Video title>

[Link to the video](https://www.youtube.com/watch?v=VIDEO_ID)

## [00:03:12.40 - 00:06:15.95](https://www.youtube.com/watch?v=VIDEO_ID&t=192)

### Summary

The speaker argues that …

### Transcript

<details>
<summary>Click to expand</summary>

So, the second point I want to make is …

</details>
```

`TextFormatter` renders the same structure as plain text, which is useful when debugging prompts.

## Interfaces

**CLI** (`app.py`, built with Click):

```sh
uv run python app.py run VIDEO_ID temporal gemma2:9b -m 180,10 -o talk.md  # full pipeline
uv run python app.py func raw VIDEO_ID -o cues.json -e text.txt            # download cues only
uv run python app.py func seg temporal cues.json -m 180,10                 # inspect segmentation
uv run python app.py func repunct temporal cues.json gemma2:9b -n 2        # try a model on 2 segments
uv run python app.py server                                                # web UI on :25999
```

**Web UI** (`gyoutube/server.py`). A single Flask form that takes a URL, a model, and a segmentation option. Progress streams back as `text/event-stream` lines, and the Markdown file is written to `OUTPUT_DIR` on the server.

**Setup:** run `uv sync`, copy `.env.example` to `.env` and fill it in, run `ollama pull gemma2:9b`, and start Ollama. Run the unit tests (segmentation, timestamps, URL parsing) with `uv run pytest`.

## Code map

```
gyoutube/
  core/            YouTubeVideo, Timestamp, Transcript/Segment/TextEntry, segmentors
  transcript_io.py fetch cues and title
  llm/             Repunctor/Summarizer interfaces, Ollama and Claude backends, prompts/
  llm_control.py   model name → backend
  formatting/      Markdown and plain-text formatters
  pipeline.py      end-to-end orchestration
  cli/, server.py, frontend/   CLI commands and Flask UI
references/        sample caption files and per-model output comparisons
tests/
```

## Retrospective

**What worked**

- **Local models were good enough.** Of the local models compared (`references/output/`), gemma2:9b gave the most convincing results. gemma2:2b, at 1.4 GB, was still readable. Claude 3.5 Sonnet did well too, but it cost money on every video.
- **Time-based segments.** They map directly onto the timestamped output and keep token use predictable. With Claude, a 300 s segment budget used about 1.3k input and 1.1k output tokens.
- **Cheap continuity.** A few overlapping cues plus a rolling window of summaries handled most boundary problems with no extra LLM calls.
- **Punctuate first, then summarize.** Summaries of clean text were better, and the readable transcript came as a free by-product.

**What to do differently**

- **Measure segment length in wall-clock time.** Auto-generated captions overlap: each cue's `duration` runs past the next cue's `start`, so summed durations come to about twice the real time. On a 94-minute auto-captioned talk, a "180 s" budget produced segments of about 91 s. On a lecture with hand-made captions, it produced about 178 s. The fix is to measure from the first cue's `start` to the last cue's end.
- **Parallelize repunctuation.** Only summarization depends on earlier segments. Repunctuation could run concurrently.
- **Trim the overlap after punctuating** so that boundary text doesn't appear twice.

**Why it was archived:** for the author's own use, general-purpose tools that can chat with a video (Gemini, NotebookLM) ended up covering the need.

## Known issues at archive time

- The Claude path is broken. `RepunctClaude.repunct` returns a bare string instead of `(err, text)`, and no Claude summarizer exists, so `run … claude` fails.
- `server.py` runs Flask with `debug=True` on `0.0.0.0`. The Werkzeug debugger allows arbitrary code execution, so never expose it beyond a trusted machine.
- `server.py` crashes if `OUTPUT_DIR` is unset.
- Timecodes aren't zero-padded below 10 seconds (for example, `00:03:5.20`).
- `build.sh` points PyInstaller at a nonexistent `gyoutube.py`. It should be `app.py`.
- The code uses the legacy static `YouTubeTranscriptApi.get_transcript`. Newer releases of the library replaced it with an instance API (`YouTubeTranscriptApi().fetch`). `uv.lock` pins 1.1.0.

## License

The code is released under the [MIT License](LICENSE).

Third-party content in this repo is **not** covered by that license. It remains the property of its original owners and is included only as educational reference material:

- `references/` contains caption transcripts of these public YouTube talks, plus LLM-generated rewrites of them that were used to compare models:
  - [Clean Code lecture](https://www.youtube.com/watch?v=7EmboKQH8lM)
  - [GDC talk](https://www.youtube.com/watch?v=oS0eaRnbC6Y)
  - [PyO3 talk](https://www.youtube.com/watch?v=UmL_CA-v3O8)
  - [Automated testing in Sea of Thieves](https://www.youtube.com/watch?v=KmaGxprTUfI)
- The prompt examples in `gyoutube/llm/prompts/` and `tests/gyoutube/llm/prompts/` quote short excerpts from third-party talks and podcasts.

If you own any of this content and want it removed, contact the repository owner through GitHub.
