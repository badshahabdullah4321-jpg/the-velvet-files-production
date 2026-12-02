# FFmpeg consistency pipeline

This is a reproducible post-production baseline, not a substitute for source-quality review. Keep an untouched source master and render to a separate output.

## Episode-wide controls
- Lock FFmpeg version and store it in the QC report.
- Use the same documented filtergraph for the episode; tune only shot-specific corrections with logged values.
- Check source dimensions, frame rate, colour range/space and audio layout before processing.
- Do not apply a blanket burgundy tint. The #5A0E1B palette applies only to canon-specified objects/scenes.
- Normalize audio consistently; listen to dialogue and transitions after processing.
- Burn subtitles only from the approved final SRT; also preserve the sidecar SRT.

## Example starting-point filtergraphs (must be tested on actual media)

Video, restrained technical normalization only:
```bash
-vf "scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2,setsar=1,format=yuv420p"
```
This does not restore detail from low-resolution sources. Avoid automatic crop/pad if the approved framing requires a different treatment.

Audio, conservative loudness normalization:
```bash
-af "loudnorm=I=-16:TP=-1.5:LRA=11"
```
Two-pass loudnorm is preferable for controlled mastering. Listen for pumping, clipped transients, hiss and dialogue masking.

Subtitle style should be defined once in a versioned ASS style file (font availability, size, outline, shadow, margins and safe area). Do not rely on device-default fonts.

## QC
- Probe output with ffprobe.
- Inspect representative frames and transitions; automated black-frame/freeze detection is a flag, not proof of quality.
- Listen to opening, middle, ending and all scene transitions.
- Confirm final runtime and resolution.
- Store command line, FFmpeg version, input/output SHA-256 and QC report.

No actual episode media has been rendered yet; these commands are examples only.
