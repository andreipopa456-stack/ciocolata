"""Per-line lip-sync visemes with Rhubarb Lip Sync (phonetic recognizer, language independent).
Writes output/align/visemes.json: {line_id: [[t_voice, shape], ...]} in VOICE time."""
import json, os, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RHUBARB = os.environ.get("RHUBARB", "/tmp/claude-0/s/944409723013/scratchpad/Rhubarb-Lip-Sync-1.14.0-Linux/rhubarb")
AUDIO = os.path.join(ROOT, "audio", "ElevenLabs_Untitled_project.mp3")
D = json.load(open(os.path.join(ROOT, "output/align/lines.json"), encoding="utf-8"))
tmp = tempfile.mkdtemp()
PAD = 0.08


def run(line):
    s, e = max(0, line["start"] - PAD), line["end"] + PAD
    wav = os.path.join(tmp, f"l{line['id']}.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{s:.3f}", "-to", f"{e:.3f}", "-i", AUDIO,
                    "-ac", "1", "-ar", "16000", wav], check=True)
    out = subprocess.run([RHUBARB, "-r", "phonetic", "-f", "tsv", "--extendedShapes", "GHX", wav],
                         capture_output=True, text=True, check=True).stdout
    cues = []
    for row in out.strip().splitlines():
        t, shape = row.split("\t")
        cues.append([round(s + float(t), 3), shape])
    return line["id"], cues


lines = D["lines"]
if len(sys.argv) > 1:
    ids = set(int(x) for x in sys.argv[1:])
    lines = [l for l in lines if l["id"] in ids]
path = os.path.join(ROOT, "output/align/visemes.json")
res = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else {}
with ThreadPoolExecutor(4) as ex:
    for lid, cues in ex.map(run, lines):
        res[str(lid)] = cues
        print(lid, len(cues), flush=True)
json.dump(res, open(path, "w", encoding="utf-8"))
