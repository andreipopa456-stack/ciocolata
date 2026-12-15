"""Step 2: align the Whisper word timings to the reference script (script/scenariu.txt).

Every script word (correct spelling, speaker, scene, line) gets a start/end time taken
from the matching Whisper word. Words Whisper heard differently (Kito -> Quito, numbers,
...) are placed inside the gap between the neighbouring matched words, proportional to
their length. Outputs:
  output/align/words.json      word-level timings with speaker, scene and line ids
  output/align/lines.json      one entry per script line (speaker, text, start, end)
  output/scene_timecodes.txt   start of each of the 19 scenes
"""
import difflib, json, re, sys, unicodedata

SCRIPT = "script/scenariu.txt"
WHISPER = "output/align/whisper_raw.json"

SPEAKERS = {"ANDREI": "Andrei", "KOFI": "Kofi", "SOFIA": "Sofia",
            "BUNICUL PEDRO": "Pedro", "DOAMNA MARIE": "Marie"}


def norm(w):
    w = unicodedata.normalize("NFD", w.lower())
    w = "".join(c for c in w if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]", "", w)


def parse_script():
    scenes, lines = [], []
    scene = None
    for raw in open(SCRIPT, encoding="utf-8"):
        s = raw.strip()
        m = re.match(r"SCENA (\d+) – (.+?) \((\d+:\d+)\)$", s)
        if m:
            scene = int(m.group(1))
            scenes.append({"scene": scene, "title": m.group(2), "guide": m.group(3)})
            continue
        m = re.match(r"(ANDREI|KOFI|SOFIA|BUNICUL PEDRO|DOAMNA MARIE): (.+)$", s)
        if m and scene:
            lines.append({"id": len(lines), "scene": scene, "speaker": SPEAKERS[m.group(1)],
                          "text": m.group(2)})
        elif s.startswith("(") and scene and lines:
            lines[-1].setdefault("after", []).append(s.strip("() "))
    return scenes, lines


def tokens(text):
    # split on whitespace and dashes joining words ("s-o", "n-o") but keep the display token
    out = []
    for tok in text.split():
        parts = [p for p in re.split(r"(?<=\w)-(?=\w)", tok)]
        for i, p in enumerate(parts):
            disp = p + ("-" if i < len(parts) - 1 else "")
            if norm(p):
                out.append(disp)
            elif out:  # pure punctuation token like "…"
                out[-1] += " " + p
    return out


def main():
    scenes, lines = parse_script()
    words = []
    for ln in lines:
        for t in tokens(ln["text"]):
            words.append({"w": t, "n": norm(t), "line": ln["id"], "scene": ln["scene"],
                          "speaker": ln["speaker"]})
    wx = json.load(open(WHISPER, encoding="utf-8"))
    hw = []
    for seg in wx["segments"]:
        for w in seg["words"]:
            for i, p in enumerate(re.split(r"(?<=\w)-(?=\w)", w["w"].strip())):
                if norm(p):
                    hw.append({"n": norm(p), "s": w["s"], "e": w["e"], "p": w["p"]})
    a = [w["n"] for w in words]
    b = [w["n"] for w in hw]
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    matched = 0
    for i, j, n in sm.get_matching_blocks():
        for k in range(n):
            words[i + k]["s"], words[i + k]["e"] = hw[j + k]["s"], hw[j + k]["e"]
            words[i + k]["m"] = "exact"
            matched += 1
    # fill gaps: script words with no exact match get times from the whisper words in the gap
    ops = sm.get_opcodes()
    for tag, i1, i2, j1, j2 in ops:
        if tag == "equal" or i1 == i2:
            continue
        if j2 > j1:
            t0, t1 = hw[j1]["s"], hw[j2 - 1]["e"]
        else:  # nothing heard: squeeze between neighbours
            t0 = words[i1 - 1]["e"] if i1 > 0 else 0.0
            t1 = hw[j1]["s"] if j1 < len(hw) else t0 + 0.3
        tot = sum(max(len(words[k]["n"]), 1) for k in range(i1, i2))
        t = t0
        for k in range(i1, i2):
            d = (t1 - t0) * max(len(words[k]["n"]), 1) / tot
            words[k]["s"], words[k]["e"] = round(t, 3), round(t + d, 3)
            words[k]["m"] = "gap" if j2 > j1 else "squeezed"
            t += d
    # line timings
    for ln in lines:
        ws = [w for w in words if w["line"] == ln["id"]]
        ln["start"], ln["end"] = ws[0]["s"], ws[-1]["e"]
        ln["n_words"] = len(ws)
        ln["n_exact"] = sum(w["m"] == "exact" for w in ws)
    # scene starts: first word of the scene's first line
    for sc in scenes:
        first = next(ln for ln in lines if ln["scene"] == sc["scene"])
        sc["start"] = first["start"]
    for i, sc in enumerate(scenes):
        sc["end"] = scenes[i + 1]["start"] if i + 1 < len(scenes) else wx["duration"]
    json.dump(words, open("output/align/words.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    json.dump({"scenes": scenes, "lines": lines, "duration": wx["duration"]},
              open("output/align/lines.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"script words {len(words)}, whisper words {len(hw)}, exact matches {matched} "
          f"({100 * matched / len(words):.1f}%)")
    for w in words:
        if w["m"] != "exact":
            pass
    return scenes, lines, words


def fmt(t):
    m, s = divmod(t, 60)
    return f"{int(m):02d}:{s:06.3f}"


if __name__ == "__main__":
    scenes, lines, words = main()
    for sc in scenes:
        print(f"Scena {sc['scene']:2d}  {fmt(sc['start'])}  ({fmt(sc['end'] - sc['start'])})  {sc['title']}")
