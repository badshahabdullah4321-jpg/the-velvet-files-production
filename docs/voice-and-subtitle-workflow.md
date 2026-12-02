# Voice and Subtitle Workflow

Status: workflow specification; no voice provider is approved yet.

## Voice preparation
- Lock screenplay dialogue before recording or synthesis.
- Give every line a stable `line_id`; a retake changes the audio revision, not the line ID.
- Assign one persistent `voice_profile_id` per fictional character. Record pitch range, pace, accent, timbre, emotional range, pronunciation lexicon and do-not-do notes.
- Use only original synthetic voices or voices with documented permission. Do not clone or imitate a real actor or private person's voice without explicit rights.
- Keep dialogue, narration, ambience, music and effects on separate tracks/stems.
- Store each line's source text, pronunciation notes, delivery note, audio filename, revision, approval state and rights evidence.
- A voice audition is not final until the human reviewer approves it.

## Audio checks
- File exists and decodes.
- Sample rate and channel layout are consistent within an episode.
- No clipping, long accidental silence, truncated words or obvious synthesis artifacts.
- Speaker identity and pronunciation match the approved character profile.
- Dialogue timing is checked against picture; do not assume generated speech duration equals script estimate.
- Final mix is reviewed on phone speakers and headphones.

## Subtitle preparation
- Generate captions from locked dialogue and align them to the final audio, not estimated script timing.
- Preserve speaker names only where the chosen subtitle style requires them.
- Check spelling, punctuation, reading speed, line length, safe-area placement, cue order and overlap.
- Recheck subtitles after any dialogue retake or edit change.
- Keep `en.srt` as the first subtitle track; other languages use separate locale files.
- Machine checks are a preflight only. Human proofreading remains mandatory.

## Release gate
A dialogue line is not final until its audio exists, decodes, matches the approved text and speaker, and has passed human review. A subtitle track is not final until it is aligned to the final cut and proofread. No provider or voice model is approved by this document.
