"""Create 14 original character voices and audition WAVs with Gemini 3.8 Flash TTS.

Requires GEMINI_API_KEY. Uses text-only voice design; no real-person cloning.
Outputs are auditions, never auto-approved final voices.
"""
from pathlib import Path
import base64, csv, hashlib, json, os, re, time, wave
from google import genai

MODEL = "gemini-3.8-flash-tts"
OUT = Path("artifacts/voice-auditions-gemini")
OUT.mkdir(parents=True, exist_ok=True)

CAST = [
("CHAR-001","Adrian Vale","male","en-GB","mid-30s male; mid-low pitch; warm dry controlled resonance; subtle educated British-influenced English; quiet authority with restrained anger beneath, measured and precise.","We don't have the whole picture. We have enough to know someone wants us looking in the wrong direction.","controlled neutral, restrained anger held underneath; become quieter and more exact near the end"),
("CHAR-002","Isabella Rourke","female","en-GB","early-30s female; mid pitch; clear focused voice with a lightly husky edge; contemporary educated British English; athletic, composed, incisive.","You answered the question I didn't ask. Try again, and this time tell me what you left out.","calm investigative delivery with a subtle warning; never melodramatic"),
("CHAR-003","Marco Venn","male","en-US","mid-30s male; mid pitch; lively slightly rough bright resonance; international English with light Mediterranean warmth; quick conversational rhythm.","I had a plan. It was a good plan, actually. Then the door opened, which was not part of the plan.","natural dry wit that turns serious as danger appears"),
("CHAR-004","Nadia Chen","female","en-US","early-30s East Asian female; mid-to-mid-high pitch; clean focused smooth resonance; clear neutral international English; analytical and composed.","The access log is clean. That's the problem. Someone didn't erase the evidence; they rewrote the system that records it.","analytical delivery with quiet concern as the implication lands"),
("CHAR-005","Elias Ward","male","en-GB","early-40s male; low pitch; deep grounded slightly weathered resonance; neutral British English; broad, steady and protective.","Stay behind me. No sudden moves. If that changes, I'll tell you before it happens.","calm protective instruction with controlled anger below the surface"),
("CHAR-006","Felix Cross","male","en-US","early-30s male; mid-low pitch; smooth slightly airy dry tone; international English with a light Northern European inflection; lean, cool and reserved.","The route is clear. The timing isn't. We leave now, or we don't leave at all.","cool practical delivery, concealing guilt"),
("CHAR-007","Victor Sable","male","en-GB","late-50s to early-60s male; low-to-mid pitch; polished silky resonance with light gravel; refined standard British English; elegant and quietly formidable.","People imagine the truth is a key. It isn't. A key opens a door. The truth decides who survives what is behind it.","soft-spoken authority, slow deliberate pauses, trace of genuine regret"),
("CHAR-008","Dr. Thomas Vale","male","en-GB","early-60s male; mid-low pitch; warm weathered voice with slight breathiness; measured contemporary British English; thoughtful and tired.","I helped build the archive. I told myself it would protect people. I was wrong about what protection would cost.","tired honesty and restrained guilt; thoughtful pauses"),
("CHAR-009","Mara Voss","female","en-GB","late-30s female; mid pitch; dry clear slightly smoky resonance; urban contemporary British English; sceptical, guarded and alert.","You want the version that makes you feel better, or the one that explains why your case disappeared?","clipped when suspicious; fear kept beneath stillness"),
("CHAR-010","Gideon Rusk","male","en-GB","late-50s male; low pitch; heavy rough-edged controlled resonance; low-register British English; imposing and economical.","I kept him alive. Don't confuse that with keeping him innocent.","flat intimidating delivery without shouting; restrained anger"),
("CHAR-011","Dr. Elara Saye","female","en-GB","late-60s female; mid pitch; clear resonance, lightly breathy but steady; educated international English with subtle British inflection; composed.","The First Key was never a person's title. It was a promise. Someone had to remember what the others agreed to forget.","quiet authority and grief conveyed through pauses"),
("CHAR-012","Lucien Krell","male","en-GB","early-to-mid-60s male; low-mid pitch; smooth cool almost-clinical resonance; refined standard British English; controlled and exact.","A stable world is not built on perfect truth. It is built on decisions made before the damage becomes irreversible.","calm institutional certainty with a tiny crack in composure"),
("CHAR-013","Rhea Mercer","female","en-US","late-30s female; mid-low pitch; firm dry focused tone; neutral international English; athletic, operationally concise and disciplined.","Two exits. One team at each. No improvising, no unnecessary force. Bring them in breathing.","disciplined command with controlled urgency"),
("CHAR-014","Helena Cross","female","en-GB","late-30s female; mid pitch; natural warm slightly textured resonance; contemporary neutral English with light British influence; resilient and candid.","You keep calling it protection. Nobody asked what I wanted. I'm telling you now: I get to choose.","grounded candour; fear transforms into resolve"),
]

def safe_name(s):
    return re.sub(r"[^a-z0-9]+","_",s.lower()).strip("_")

def write_audio(path, payload):
    data = getattr(payload, "data", None)
    if not data:
        raise RuntimeError(f"No audio data returned for {path.name}")
    raw = base64.b64decode(data)
    mime = (getattr(payload, "mime_type", None) or "").lower()
    if raw.startswith(b"RIFF"):
        path.write_bytes(raw)
    elif mime.startswith("audio/l16"):
        # Gemini may return headerless 16-bit PCM at 24 kHz, mono.
        with wave.open(str(path), "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(24000)
            wf.writeframes(raw)
    else:
        raise RuntimeError("Unsupported audio payload for " + path.name + ": " + (mime or "unknown MIME type"))
    return path.read_bytes()

def main():
    key = os.environ.get("GEMINI_API_KEY")
    if not key:
        raise SystemExit("GEMINI_API_KEY secret is missing; no request was sent.")
    client = genai.Client(api_key=key, http_options={"api_version":"v1beta"})
    rows=[]
    for char_id,name,gender,language,persona,line,acting in CAST:
        print(f"Designing {char_id} — {name}", flush=True)
        voice = client.voices.create(
            store=True,
            voice={
                "model": MODEL,
                "type": "prompted",
                "display_name": f"Velvet Files — {name}",
                "gender": gender,
                "language_code": language,
                "prompted": {"input": persona},
            },
        )
        preview_path = OUT / f"{char_id}_{safe_name(name)}_voice-design-preview.wav"
        preview_raw = write_audio(preview_path, voice.sample_audio)
        interaction = client.interactions.create(
            model=MODEL,
            input=[{
                "type":"user_input",
                "content":[{
                    "type":"text",
                    "text":line,
                    "annotations":[{"type":"speech_metadata","style":acting}],
                }],
            }],
            response_format={"type":"audio"},
            generation_config={"speech_config":[{"voice":voice.id}]},
        )
        audition_path = OUT / f"{char_id}_{safe_name(name)}_audition.wav"
        audio_obj = interaction.output_audio
        raw = write_audio(audition_path, audio_obj)
        rows.append({
            "character_id":char_id,"character":name,"model":MODEL,
            "voice_id":voice.id,"language_code":language,
            "preview_file":preview_path.name,"preview_sha256":hashlib.sha256(preview_raw).hexdigest(),
            "audition_file":audition_path.name,"audition_sha256":hashlib.sha256(raw).hexdigest(),
            "status":"GENERATED_NOT_REVIEWED_NOT_APPROVED",
            "persona":persona,"acting_direction":acting,"dialogue":line,
        })
        print(f"Generated {char_id} — {name}", flush=True)
        time.sleep(1)
    with (OUT/"manifest.csv").open("w",newline="",encoding="utf-8") as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]))
        writer.writeheader(); writer.writerows(rows)
    (OUT/"README.txt").write_text(
        "Gemini 3.8 Flash TTS: 14 original text-designed character voices. "
        "Each character has a voice-design preview and a directed dialogue audition. "
        "No real-person voice cloning. These are NOT final casting approvals. "
        "Gemini free-tier inputs/outputs may be used by Google to improve products. "
        "Review provider terms, privacy, quota, commercial-use rights and YouTube rules "
        "before production. User listening and explicit approval are mandatory.\n",
        encoding="utf-8")
    print(json.dumps({"characters_generated":len(rows),"wav_files":len(rows)*2,"approved":0,"model":MODEL},indent=2))

if __name__ == "__main__":
    main()
