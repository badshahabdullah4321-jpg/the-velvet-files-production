# Kokoro dramatic delivery tuning profile

## Status
This is an audition/tuning protocol, not proof that Kokoro can deliver final-cast dramatic acting. All generated audio remains unreviewed until listened to and explicitly approved.

## Text preparation
- Preserve the canonical screenplay and dialogue meaning.
- Prepare a separate spoken-performance copy; do not silently rewrite canonical dialogue.
- Prefer shorter speakable clauses where the actor's breath and intention naturally change.
- Use commas for light phrasing and full stops for completed thoughts.
- Use ellipses sparingly and only where the character genuinely trails off; avoid using punctuation as a substitute for acting direction.
- Keep semicolons rare; compare them against full stops rather than assuming they create a reliable pause.

## Controlled speed audition
For each character, render the exact same dialogue and voice at:
- 0.90
- 0.93
- 0.95

Do not assume slower is automatically more human. Score intelligibility, cadence, emotional credibility, timing, and artefacts. Keep model version, voice ID, text, sample rate, and all other settings identical during this comparison.

## Voice selection and blending
- Start with one voice ID per character and establish a clean baseline.
- Only audition blends after the single-voice baseline is scored.
- Blends are wrapper/runtime-specific: some Kokoro frontends expose weighted voice mixing, but the upstream Python KPipeline interface must not be assumed to accept a blend expression directly.
- Where a tested runtime supports it, compare same-language blends first and record exact component IDs and weights. Reject blends that blur diction, age impression, accent, or cast distinction.
- Never present a blended voice as a separately trained or cloned actor identity.

## Emotional performance limitation
Kokoro does not provide reliable semantic emotion instruction in its standard plain-text pipeline. Punctuation, speed, and voice selection can influence delivery but cannot guarantee anger, grief, fear, subtext, breath acting, or scene-specific performance. If a line needs a strong emotional turn and the output remains flat, reject it rather than over-processing it.

## Blind review scorecard
Score each take from 1–5 for:
1. Naturalness and human cadence
2. Emotional credibility / subtext
3. Character fit
4. Diction and intelligibility
5. Timing and pause placement
6. Cast distinctiveness
7. Audio cleanliness

Compare takes without showing the listener the speed setting where practical. Any robotic cadence, metallic timbre, clipping, hiss, echo, warble, pronunciation error, or unstable voice identity is a critical rejection regardless of average score.

## Production gate
Kokoro is a baseline/backup audition engine only. It is not automatically promoted to final series dubbing. A voice requires:
- repeatable results across several lines and emotional contexts;
- consistent identity across episodes;
- acceptable dialogue timing and intelligibility;
- verified commercial-use rights for the exact model/runtime/dependencies;
- explicit user approval.

## Important implementation note
The current Kokoro audition generator uses one fixed speed (0.96). The 0.90/0.93/0.95 sweep described above is a proposed controlled test and must not be reported as generated until the workflow has actually run and its WAV artifacts have been inspected.
