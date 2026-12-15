"""Romanian subtitles + scene timecodes from the aligned words (script spellings).

Writes:
  output/align/subtitles_audio.srt  (voice timeline, as transcribed)
  output/subtitles_ro.srt           (film timeline, with the holds)
  output/scene_timecodes.txt
"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from film.timeline import a2f, build, holds, film_duration

MAXC = 40       # characters per subtitle row
MIN_DUR = 1.3


def ts(t):
    t = max(0, t)
    h, r = divmod(t, 3600)
    m, s = divmod(r, 60)
    ms = int(round((s - int(s)) * 1000))
    if ms == 1000:
        ms = 999
    return f"{int(h):02d}:{int(m):02d}:{int(s):02d},{ms:03d}"


def mmss(t):
    m, s = divmod(t, 60)
    return f"{int(m):02d}:{s:05.2f}"


def sentences(ws):
    cur = []
    for w in ws:
        cur.append(w)
        if re.search(r"[.!?…]['”»]?$", w["w"].rstrip()) or (w["w"].endswith(":") and len(cur) > 6):
            yield cur
            cur = []
    if cur:
        yield cur


def chunk(sent):
    """split a sentence into cues of <= 2 rows x MAXC chars, preferring commas."""
    text_len = lambda ws: len(join(ws))
    if text_len(sent) <= MAXC * 2 - 4:
        return [sent]
    # split at the comma nearest the middle, else at middle word
    best, bi = None, None
    for i in range(2, len(sent) - 1):
        if sent[i - 1]["w"].endswith((",", ";", ":", "—")):
            d = abs(text_len(sent[:i]) - text_len(sent) / 2)
            if best is None or d < best:
                best, bi = d, i
    if bi is None:
        tot, acc = text_len(sent), 0
        for i, w in enumerate(sent):
            acc += len(w["w"]) + 1
            if acc >= tot / 2:
                bi = i + 1
                break
    return chunk(sent[:bi]) + chunk(sent[bi:])


def join(ws):
    s = ""
    for w in ws:
        if s.endswith("-") or not s:
            s += w["w"]
        else:
            s += " " + w["w"]
    return s


def two_rows(text):
    if len(text) <= MAXC:
        return text
    words = text.split(" ")
    best = None
    for i in range(1, len(words)):
        a, b = " ".join(words[:i]), " ".join(words[i:])
        sc = max(len(a), len(b))
        if best is None or sc < best[0]:
            best = (sc, a + "\n" + b)
    return best[1]


def cues(words, tmap):
    out = []
    lines = {}
    for w in words:
        lines.setdefault(w["line"], []).append(w)
    for lid in sorted(lines):
        for sent in sentences(lines[lid]):
            for c in chunk(sent):
                out.append({"s": tmap(c[0]["s"]), "e": tmap(c[-1]["e"]), "t": two_rows(join(c)),
                            "speaker": c[0]["speaker"]})
    merged = []
    for c in out:   # merge cues too short to read into the following one (same speaker, fits 2 rows)
        if merged and (merged[-1]["e"] - merged[-1]["s"] < 1.1) and merged[-1]["speaker"] == c["speaker"] \
                and len(merged[-1]["t"].replace("\n", " ") + " " + c["t"].replace("\n", " ")) <= 2 * MAXC:
            m = merged[-1]
            m["t"] = two_rows(m["t"].replace("\n", " ") + " " + c["t"].replace("\n", " "))
            m["e"] = c["e"]
        else:
            merged.append(dict(c))
    out = merged
    for i, c in enumerate(out):
        nxt = out[i + 1]["s"] if i + 1 < len(out) else c["e"] + 2
        c["e"] = min(max(c["e"] + 0.35, c["s"] + MIN_DUR), nxt - 0.04)
    return out


def write_srt(path, cs):
    with open(path, "w", encoding="utf-8") as f:
        for i, c in enumerate(cs, 1):
            f.write(f"{i}\n{ts(c['s'])} --> {ts(c['e'])}\n{c['t']}\n\n")


if __name__ == "__main__":
    build()
    words = json.load(open("output/align/words.json", encoding="utf-8"))
    d = json.load(open("output/align/lines.json", encoding="utf-8"))
    write_srt("output/align/subtitles_audio.srt", cues(words, lambda t: t))
    write_srt("output/subtitles_ro.srt", cues(words, a2f))
    with open("output/scene_timecodes.txt", "w", encoding="utf-8") as f:
        f.write("Călătorie în lumea ciocolatei – începutul fiecărei scene\n")
        f.write("film = timpul în film_final.mp4 (cu pauzele adăugate); voce = timpul în audio/narration\n\n")
        f.write(f"{'Scena':<6}{'film':>10}{'voce':>10}{'durată voce':>13}   Titlu\n")
        for sc in d["scenes"]:
            fstart = a2f(sc["start"])
            if sc["scene"] == 1:
                fstart = 0.0
            f.write(f"{sc['scene']:<6}{mmss(fstart):>10}{mmss(sc['start']):>10}{mmss(sc['end'] - sc['start']):>13}   "
                    f"{sc['title']}\n")
        f.write("\nPauze adăugate în imagine (doar muzică și ambianță, vocea nu este modificată):\n")
        off = 0
        for h in holds():
            f.write(f"  {h['kind']:<12} la voce {mmss(h['at'])}  -> film {mmss(h['at'] + off)}  +{h['dur']:.1f} s\n")
            off += h["dur"]
        f.write(f"\nDurata filmului: {mmss(film_duration())}\n")
    print(open("output/scene_timecodes.txt", encoding="utf-8").read())
