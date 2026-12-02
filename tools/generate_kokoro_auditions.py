"""Generate first-pass, non-final voice auditions with Kokoro-82M.

This script uses original character dialogue and one distinct stock voice per
character. It does not clone or imitate real people. Audio is audition material
only; no voice is approved automatically.
"""
from pathlib import Path
import csv
import hashlib
import json

import soundfile as sf
from kokoro import KPipeline

OUT = Path("artifacts/voice-auditions")
OUT.mkdir(parents=True, exist_ok=True)

# Kokoro stock voices; these are starting candidates, not final casting.
CAST = [
    ("CHAR-001", "Adrian Vale", "am_michael", "We don't have the whole picture. We have enough to know someone wants us looking in the wrong direction."),
    ("CHAR-002", "Isabella Rourke", "bf_isabella", "You answered the question I didn't ask. Try again, and this time tell me what you left out."),
    ("CHAR-003", "Marco Venn", "am_adam", "I had a plan. It was a good plan, actually. Then the door opened, which was not part of the plan."),
    ("CHAR-004", "Nadia Chen", "af_nicole", "The access log is clean. That's the problem. Someone didn't erase the evidence; they rewrote the system that records it."),
    ("CHAR-005", "Elias Ward", "bm_george", "Stay behind me. No sudden moves. If that changes, I'll tell you before it happens."),
    ("CHAR-006", "Felix Cross", "bm_lewis", "The route is clear. The timing isn't. We leave now, or we don't leave at all."),
    ("CHAR-007", "Victor Sable", "bm_fable", "People imagine the truth is a key. It isn't. A key opens a door. The truth decides who survives what is behind it."),
    ("CHAR-008", "Dr. Thomas Vale", "bm_daniel", "I helped build the archive. I told myself it would protect people. I was wrong about what protection would cost."),
    ("CHAR-009", "Mara Voss", "bf_alice", "You want the version that makes you feel better, or the one that explains why your case disappeared?"),
    ("CHAR-010", "Gideon Rusk", "am_onyx", "I kept him alive. Don't confuse that with keeping him innocent."),
    ("CHAR-011", "Dr. Elara Saye", "bf_emma", "The First Key was never a person's title. It was a promise. Someone had to remember what the others agreed to forget."),
    ("CHAR-012", "Lucien Krell", "am_echo", "A stable world is not built on perfect truth. It is built on decisions made before the damage becomes irreversible."),
    ("CHAR-013", "Rhea Mercer", "af_sarah", "Two exits. One team at each. No improvising, no unnecessary force. Bring them in breathing."),
    ("CHAR-014", "Helena Cross", "af_bella", "You keep calling it protection. Nobody asked what I wanted. I'm telling you now: I get to choose."),
]

# Kokoro uses separate pipelines for American and British English voice packs.
pipelines = {
    "a": KPipeline(lang_code="a"),
    "b": KPipeline(lang_code="b"),
}
VOICE_LANG = {
    "am_michael": "a", "am_adam": "a", "af_nicole": "a",
    "am_onyx": "a", "am_echo": "a", "af_sarah": "a", "af_bella": "a",
    "bf_isabella": "b", "bm_george": "b", "bm_lewis": "b",
    "bm_fable": "b", "bm_daniel": "b", "bf_alice": "b", "bf_emma": "b",
}

rows = []
for char_id, name, voice, dialogue in CAST:
    lang = VOICE_LANG[voice]
    pipeline = pipelines[lang]
    audio_chunks = []
    for _, _, audio in pipeline(dialogue, voice=voice, speed=0.96, split_pattern=r"\n+"):
        audio_chunks.append(audio)
    if not audio_chunks:
        raise RuntimeError(f"No audio generated for {char_id}")
    import numpy as np
    audio = np.concatenate(audio_chunks)
    path = OUT / f"{char_id}_{name.lower().replace(' ', '_')}.wav"
    sf.write(path, audio, 24000, subtype="PCM_16")
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    rows.append({
        "character_id": char_id,
        "character": name,
        "candidate_voice": voice,
        "language_pipeline": lang,
        "file": path.name,
        "sample_rate_hz": 24000,
        "duration_seconds": round(len(audio) / 24000, 2),
        "sha256": digest,
        "status": "GENERATED_NOT_REVIEWED_NOT_APPROVED",
        "dialogue": dialogue,
    })
    print(f"Generated {char_id}: {path.name}")

with (OUT / "manifest.csv").open("w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    writer.writeheader()
    writer.writerows(rows)

(OUT / "README.txt").write_text(
    "The 14 WAV files are first-pass synthetic auditions generated with "
    "Kokoro-82M stock voices. They are NOT final casting approvals. "
    "Listen to each file and review pronunciation, naturalness, emotion, "
    "distinctiveness, and continuity before selecting any voice. "
    "The voices are model presets, not clones of named actors.\n",
    encoding="utf-8",
)
print(json.dumps({"generated": len(rows), "approved": 0, "output": str(OUT)}, indent=2))
