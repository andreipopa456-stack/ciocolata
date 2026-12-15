"""Film timeline = voice timeline + holds inserted in silences (the voice itself is never altered).

a2f(t): audio time -> film time.  f2a(t): film time -> audio time (None while a hold is playing,
together with the hold info).
"""
import json, os, subprocess, re, functools

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AUDIO = os.path.join(ROOT, "audio", "ElevenLabs_Untitled_project.mp3")
LINES = os.path.join(ROOT, "output", "align", "lines.json")
WORDS = os.path.join(ROOT, "output", "align", "words.json")
TL = os.path.join(ROOT, "output", "align", "timeline.json")
FPS = 24

# (kind, anchor, seconds)
HOLDS_PLAN = [
    ("intro", "start", 6.0),
    ("map_ghana", "scene:3", 4.0),
    ("map_ecuador", "scene:4", 4.0),
    ("part2", "scene:5", 3.0),
    ("map_belgium", "scene:11", 6.0),
    ("map_home", "scene:19", 5.0),
    ("q1", "after_line:104", 7.0),
    ("q2", "after_line:105", 7.0),
    ("q3", "after_line:106", 7.0),
    ("q4", "after_line:107", 7.0),
    ("q5", "after_line:108", 7.0),
    ("outro", "end", 8.0),
]


@functools.lru_cache(None)
def silences():
    out = subprocess.run(["ffmpeg", "-i", AUDIO, "-af", "silencedetect=n=-42dB:d=0.12", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    st = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", out)]
    en = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", out)]
    return list(zip(st, en))


def cut_point(t_hint, lo, hi):
    """middle of the longest silence overlapping [lo, hi] (closest to hint as tie-break)."""
    best = None
    for s, e in silences():
        a, b = max(s, lo), min(e, hi)
        if b - a > 0.05:
            score = (b - a) - 0.01 * abs((a + b) / 2 - t_hint)
            if best is None or score > best[0]:
                best = (score, (a + b) / 2)
    return best[1] if best else t_hint


def build():
    d = json.load(open(LINES, encoding="utf-8"))
    L, dur = d["lines"], d["duration"]
    holds = []
    for kind, anchor, sec in HOLDS_PLAN:
        if anchor == "start":
            t = 0.0
        elif anchor == "end":
            t = dur
        elif anchor.startswith("scene:"):
            sc = int(anchor.split(":")[1])
            i = next(i for i, l in enumerate(L) if l["scene"] == sc)
            t = cut_point(L[i]["start"], L[i - 1]["end"] - 0.25, L[i]["start"] + 0.1)
        else:
            i = int(anchor.split(":")[1])
            t = cut_point(L[i]["end"], L[i]["end"] - 0.1, L[i + 1]["start"] + 0.1)
        holds.append({"kind": kind, "at": round(t, 3), "dur": sec})
    holds.sort(key=lambda h: h["at"])
    json.dump({"fps": FPS, "audio_duration": dur, "holds": holds}, open(TL, "w", encoding="utf-8"), indent=1)
    return holds


@functools.lru_cache(None)
def holds():
    if not os.path.exists(TL):
        build()
    return json.load(open(TL, encoding="utf-8"))["holds"]


def a2f(t):
    off = 0.0
    for h in holds():
        if t >= h["at"] and not (h["kind"] == "outro"):
            off += h["dur"]
        elif h["kind"] == "intro":
            off += h["dur"]
    return t + off


def f2a(tf):
    """returns (audio_time or None, hold or None, time_into_hold)"""
    off = 0.0
    for h in holds():
        start = h["at"] + off
        if tf < start:
            return tf - off, None, 0.0
        if tf < start + h["dur"]:
            return None, h, tf - start
        off += h["dur"]
    return tf - off, None, 0.0


def film_duration():
    a = json.load(open(TL, encoding="utf-8"))
    return a["audio_duration"] + sum(h["dur"] for h in a["holds"])


if __name__ == "__main__":
    for h in build():
        print(h)
    print("film duration", film_duration())
