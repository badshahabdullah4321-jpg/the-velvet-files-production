"""Generate first-pass dramatic voice-design auditions with Qwen3-TTS.

One designed synthetic voice per character. These are audition candidates only,
not approved final voices. No real-person voice reference or cloning is used.
"""
from pathlib import Path
import csv, hashlib, json, os, re
import soundfile as sf
import torch
from qwen_tts import Qwen3TTSModel

OUT = Path("artifacts/voice-auditions-qwen3")
OUT.mkdir(parents=True, exist_ok=True)
MODEL_ID = "Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign"

CAST = [
("CHAR-001","Adrian Vale","We don't have the whole picture. We have enough to know someone wants us looking in the wrong direction.","Adult male, mid-low pitch, warm dry controlled resonance, subtle educated British-influenced English, measured pace. Quiet authority. Deliver as controlled neutral with restrained anger held underneath; become quieter and more exact near the end."),
("CHAR-002","Isabella Rourke","You answered the question I didn't ask. Try again, and this time tell me what you left out.","Adult female, mid pitch, clear focused voice with a lightly husky edge, contemporary educated British English, precise medium pace. Calm investigative delivery with a subtle warning, never melodramatic."),
("CHAR-003","Marco Venn","I had a plan. It was a good plan, actually. Then the door opened, which was not part of the plan.","Adult male, mid pitch, lively slightly rough bright resonance, international English with light Mediterranean warmth, quick conversational rhythm. Natural dry wit that turns serious as danger appears."),
("CHAR-004","Nadia Chen","The access log is clean. That's the problem. Someone didn't erase the evidence; they rewrote the system that records it.","Adult female, mid-to-mid-high pitch, clean focused smooth resonance, clear neutral international English, even efficient pace. Analytical delivery with quiet concern as the implication lands."),
("CHAR-005","Elias Ward","Stay behind me. No sudden moves. If that changes, I'll tell you before it happens.","Adult male, low pitch, deep grounded slightly weathered resonance, neutral British English, slow-to-medium pace, economical phrasing. Calm protective instruction with controlled anger below the surface."),
("CHAR-006","Felix Cross","The route is clear. The timing isn't. We leave now, or we don't leave at all.","Adult male, mid-low pitch, smooth slightly airy dry tone, international English with a light Northern European inflection, medium-fast pace. Cool practical delivery, concealing guilt."),
("CHAR-007","Victor Sable","People imagine the truth is a key. It isn't. A key opens a door. The truth decides who survives what is behind it.","Older adult male, low-to-mid pitch, polished silky resonance with light gravel, refined standard British English, slow deliberate pace and meaningful pauses. Soft-spoken authority, a trace of genuine regret."),
("CHAR-008","Dr. Thomas Vale","I helped build the archive. I told myself it would protect people. I was wrong about what protection would cost.","Older adult male, mid-low pitch, warm weathered voice with slight breathiness, measured contemporary British English, slow-medium pace with thoughtful pauses. Tired honesty and restrained guilt."),
("CHAR-009","Mara Voss","You want the version that makes you feel better, or the one that explains why your case disappeared?","Adult female, mid pitch, dry clear slightly smoky resonance, urban contemporary British English, medium-fast and clipped when suspicious. Sceptical, guarded, with fear kept beneath stillness."),
("CHAR-010","Gideon Rusk","I kept him alive. Don't confuse that with keeping him innocent.","Adult male, low pitch, heavy rough-edged controlled resonance, low-register British English, slow deliberate pace. Flat intimidating delivery without shouting; restrained anger."),
("CHAR-011","Dr. Elara Saye","The First Key was never a person's title. It was a promise. Someone had to remember what the others agreed to forget.","Mature adult female, mid pitch, clear resonance, lightly breathy but steady, educated international English with subtle British inflection, slow precise pace. Quiet authority and grief conveyed through pauses."),
("CHAR-012","Lucien Krell","A stable world is not built on perfect truth. It is built on decisions made before the damage becomes irreversible.","Adult male, low-mid pitch, smooth cool almost-clinical resonance, refined standard British English, slow exact delivery. Calm institutional certainty with a tiny crack in composure."),
("CHAR-013","Rhea Mercer","Two exits. One team at each. No improvising, no unnecessary force. Bring them in breathing.","Adult female, mid-low pitch, firm dry focused tone, neutral international English, medium-fast operationally concise delivery. Disciplined command with controlled urgency."),
("CHAR-014","Helena Cross","You keep calling it protection. Nobody asked what I wanted. I'm telling you now: I get to choose.","Adult female, mid pitch, natural warm slightly textured resonance, contemporary neutral English with light British influence, medium conversational pace. Grounded candour; fear transforms into resolve."),
]

def safe_name(s):
    return re.sub(r"[^a-z0-9]+","_",s.lower()).strip("_")

def main():
    # Keep one model resident; no external voice samples or cloning.
    model = Qwen3TTSModel.from_pretrained(
        MODEL_ID,
        device_map="cpu",
        dtype=torch.bfloat16,
    )
    rows=[]
    for char_id,name,line,direction in CAST:
        wavs,sr = model.generate_voice_design(
            text=line,
            language="English",
            instruct=direction,
        )
        audio=wavs[0]
        path=OUT/f"{char_id}_{safe_name(name)}.wav"
        sf.write(path,audio,sr,subtype="PCM_16")
        rows.append({
            "character_id":char_id,
            "character":name,
            "model":MODEL_ID,
            "language":"English",
            "file":path.name,
            "sample_rate_hz":sr,
            "duration_seconds":round(len(audio)/sr,2),
            "sha256":hashlib.sha256(path.read_bytes()).hexdigest(),
            "status":"GENERATED_NOT_REVIEWED_NOT_APPROVED",
            "voice_direction":direction,
            "dialogue":line,
        })
        print(f"Generated {char_id} — {name}")
    with (OUT/"manifest.csv").open("w",newline="",encoding="utf-8") as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]))
        writer.writeheader(); writer.writerows(rows)
    (OUT/"README.txt").write_text(
        "14 first-pass Qwen3-TTS VoiceDesign WAV auditions. One original "
        "synthetic voice designed from text instructions per character. "
        "No real-person voice cloning. These are NOT final casting approvals. "
        "Listen for naturalness, acting, diction, identity distinction, "
        "pronunciation and artefacts. User approval is mandatory.\n",
        encoding="utf-8",
    )
    print(json.dumps({"generated":len(rows),"approved":0,"model":MODEL_ID},indent=2))

if __name__=="__main__":
    main()
