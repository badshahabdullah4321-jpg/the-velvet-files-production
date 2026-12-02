# CPU Editing, Subtitle and Media QC Tools

These utilities prepare and inspect an episode edit without a GPU. They do not generate footage or certify creative quality.

## 1. Prepare the episode edit list

Fill `edit/edit_decision_list.csv` with a unique integer `order`, `source_filename`, and optional paired `in_time` / `out_time` values in seconds. Use filenames relative to the chosen media root.

Build a deterministic FFmpeg concat manifest:

```bash
python tools/build_ffmpeg_concat_manifest.py episodes/S01E01/edit/edit_decision_list.csv --media-root episodes/S01E01/assets --output episodes/S01E01/edit/concat.ffconcat
```

This only writes an edit manifest. Before stream-copy concatenation, inspect every source file and ensure the streams/codecs, time bases, dimensions, frame rates and audio layouts are compatible. If they are not compatible, normalize or re-encode deliberately. Do not assume that a manifest PASS means the resulting movie is valid.

Example concat command after compatibility is confirmed:

```bash
ffmpeg -f concat -safe 0 -i episodes/S01E01/edit/concat.ffconcat -c copy episodes/S01E01/edit/assembly-review.mp4
```

## 2. Check subtitles

```bash
python tools/lint_subtitles.py episodes/S01E01/subtitles/en.srt
```

Defaults flag subtitle overlap or malformed timing as errors and warn when a line exceeds 42 characters or reading speed exceeds 20 characters per second. These are configurable editorial guardrails, not universal broadcast standards. Proofread and review subtitle timing against the final audio.

## 3. Inspect the finished MP4

```bash
python tools/inspect_episode_media.py episodes/S01E01/edit/assembly-review.mp4 --json-out episodes/S01E01/qc/media-report.json
```

The inspector requires `ffprobe` and checks 1920x1080, 16:9, 15–20 minute runtime, a video stream and an audio stream. H.264/AAC and MP4 are delivery targets; deviations are reported. This technical preflight cannot detect poor acting, visual artifacts, continuity errors, bad mixing, copyright problems, or whether the story is good.

## 4. Test tools

```bash
python -m unittest discover -s tests -p "test_*.py" -v
python -m py_compile tools/*.py
```

The GitHub Actions workflow runs the standard-library unit tests and Python syntax checks on relevant pushes and pull requests. A green CI run proves only those tests pass; it does not prove a rendered episode exists.
