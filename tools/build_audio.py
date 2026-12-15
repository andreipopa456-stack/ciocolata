"""Build the three audio tracks on the FILM timeline and mix them.
  voice   : narration.mp3, untouched, with silence inserted at the holds (picture-only pauses)
  effects : ambience + sound effects (synthesized, film/sound.py)
  music   : synthesized score (film/music.py)
Music and ambience sit about −21 / −23 dB under speech and rise in pauses (automatic ducking from the voice).

usage: build_audio.py part1 [--mux output/render/part1_video.mp4]   or   build_audio.py full
"""
import os, sys, json, argparse, subprocess
import numpy as np
import soundfile as sf

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from film import timeline as TLm
from film.director import Ctx
from film import sound, music, cues
from film.sound import SR, N

OUT = os.path.join(ROOT, "output")


def db(x):
    return 10 ** (x / 20)


def load_voice():
    cache = os.path.join(OUT, "render", "voice_48k.npy")
    if os.path.exists(cache):
        return np.load(cache)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", TLm.AUDIO, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    v = np.frombuffer(raw, np.float32).copy()
    os.makedirs(os.path.dirname(cache), exist_ok=True)
    np.save(cache, v)
    return v


def voice_on_film(v, film_len):
    """place the voice on the film timeline: silence where the picture holds."""
    out = np.zeros(N(film_len), np.float32)
    holds = [h for h in TLm.holds() if h["kind"] != "outro"]
    a_pos = 0.0
    for h in holds + [None]:
        a_end = h["at"] if h else len(v) / SR
        seg = v[N(a_pos):N(a_end)]
        f0 = TLm.a2f(a_pos) if a_pos > 0 else TLm.a2f(0.0)
        if h is not None and h["kind"] == "intro":
            a_pos = a_end
            continue
        o = N(f0)
        L = min(len(seg), len(out) - o)
        if L > 0:
            out[o:o + L] = seg[:L]
        a_pos = a_end
    return out


def duck_env(voice, hop=0.01):
    """1 while someone speaks (with look-ahead and hang-over), 0 in pauses; smoothed."""
    h = N(hop)
    n = len(voice) // h
    rms = np.sqrt(np.mean(voice[:n * h].reshape(n, h) ** 2, axis=1) + 1e-12)
    act = (20 * np.log10(rms) > -42).astype(np.float32)
    # fill short gaps between words (< 0.7 s) so the bed does not pump
    gap = int(0.7 / hop)
    idx = np.where(act > 0)[0]
    for a, b in zip(idx[:-1], idx[1:]):
        if 1 < b - a <= gap:
            act[a:b] = 1
    # look-ahead 0.25 s, hang 0.3 s
    la, hg = int(0.25 / hop), int(0.3 / hop)
    act2 = act.copy()
    for k in range(1, la + 1):
        act2[:-k] = np.maximum(act2[:-k], act[k:])
    for k in range(1, hg + 1):
        act2[k:] = np.maximum(act2[k:], act[:-k])
    # asymmetric smoothing: fast down (0.15 s), slow up (0.9 s)
    e = np.zeros_like(act2)
    cur = 1.0
    a_dn, a_up = hop / 0.15, hop / 0.9
    for i, x in enumerate(act2):
        cur += (x - cur) * (a_dn if x > cur else a_up)
        e[i] = cur
    full = np.interp(np.arange(len(voice)) / SR, (np.arange(n) + 0.5) * hop, e)
    return full.astype(np.float32), act


def speech_level(voice):
    h = N(0.05)
    n = len(voice) // h
    rms = np.sqrt(np.mean(voice[:n * h].reshape(n, h) ** 2, axis=1) + 1e-12)
    d = 20 * np.log10(rms)
    return float(20 * np.log10(np.sqrt(np.mean(rms[d > -40] ** 2))))


def place(bus, x, t, gain=1.0, fi=0.0, fo=0.0):
    if x.ndim == 1:
        x = np.vstack([x, x])
    x = x.copy()
    if fi > 0:
        k = min(N(fi), x.shape[1])
        x[:, :k] *= np.linspace(0, 1, k)
    if fo > 0:
        k = min(N(fo), x.shape[1])
        x[:, -k:] *= np.linspace(1, 0, k)
    o = N(t)
    if o >= bus.shape[1]:
        return
    if o < 0:
        x, o = x[:, -o:], 0
    L = min(x.shape[1], bus.shape[1] - o)
    bus[:, o:o + L] += x[:, :L] * gain


def build(part, film_end=None, film_start=0.0):
    c0 = Ctx(0)
    sheet = cues.PARTS[part](c0)
    end = film_end or sheet["end"]
    film_start = sheet.get("start", film_start)
    v = load_voice()
    voice = voice_on_film(v, end)[N(film_start):]
    end -= film_start
    env, _ = duck_env(voice)
    V = speech_level(v)
    print(f"speech level {V:.1f} dBFS")
    n = min(N(end), len(voice))
    voice, env = voice[:n], env[:n]
    fx = np.zeros((2, n), np.float32)
    mu = np.zeros((2, n), np.float32)
    # music
    for t0, t1, style, rel in sheet["music"]:
        x = music.render(style, t1 - t0)
        place(mu, x, t0 - film_start, db(rel), fi=1.5, fo=2.5)
    # ambience
    am = np.zeros((2, n), np.float32)
    for t0, t1, name, rel in sheet["amb"]:
        x = sound.amb(name, t1 - t0)
        place(am, x, t0 - film_start, db(rel), fi=0.6, fo=0.6)
    # effects
    sf_bus = np.zeros((2, n), np.float32)
    for t, name, rel, seed, p in sheet["sfx"]:
        x = sound.sfx(name, seed)
        if x.ndim == 1:
            x = sound.pan(x, p)
        place(sf_bus, x, t - film_start, db(rel))
    # levels (all stems are normalised to −20 dBFS RMS before these gains)
    base = V + 20                                     # dB to bring a −20 dBFS stem to speech level
    mus_under, mus_rise = -21.0, 7.0
    amb_under, amb_rise = -23.0, 6.0
    sfx_rel, sfx_duck = -4.0, -4.0
    g_m = db(base + mus_under) * db(mus_rise * (1 - env))
    g_a = db(base + amb_under) * db(amb_rise * (1 - env))
    g_s = db(base + sfx_rel) * db(sfx_duck * env)
    mu *= g_m[None, :n]
    fx = am * g_a[None, :n] + sf_bus * g_s[None, :n]
    vo = np.vstack([voice, voice])
    mix = vo + fx + mu
    pk = np.abs(mix).max()
    print(f"mix peak {20*np.log10(pk):.1f} dBFS; voice peak {20*np.log10(np.abs(voice).max()):.1f}")
    if pk > 0.97:
        # keep the voice untouched: only pull the beds down at the overs
        over = np.max(np.abs(mix), axis=0)
        g = np.minimum(1.0, np.maximum(0, (0.97 - np.abs(voice)) / (np.max(np.abs(fx + mu), axis=0) + 1e-9)))
        g = np.minimum.accumulate(g[::-1])[::-1] if False else g
        from scipy.ndimage import minimum_filter1d, uniform_filter1d
        g = uniform_filter1d(minimum_filter1d(g, N(0.02)), N(0.01))
        fx *= g
        mu *= g
        mix = vo + fx + mu
        print(f"  limited beds; new peak {20*np.log10(np.abs(mix).max()):.1f}")
    # report balance
    act = env > 0.9
    def rdb(x, m):
        return 20 * np.log10(np.sqrt(np.mean(x[:, m] ** 2)) + 1e-12)
    print(f"under speech: voice {rdb(vo, act):.1f}  music {rdb(mu, act):.1f}  effects {rdb(fx, act):.1f} dBFS")
    print(f"in pauses   : music {rdb(mu, ~act):.1f}  effects {rdb(fx, ~act):.1f} dBFS")
    return vo, fx, mu, mix


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("part")
    ap.add_argument("--mux", default=None)
    a = ap.parse_args()
    vo, fx, mu, mix = build(a.part)
    d = os.path.join(OUT, "render")
    os.makedirs(d, exist_ok=True)
    paths = {}
    for name, x in (("voice", vo), ("effects", fx), ("music", mu), ("mix", mix)):
        p = os.path.join(d, f"{a.part}_audio_{name}.wav")
        if a.part == "full" and name != "mix":
            p = os.path.join(OUT, f"audio_{name}.wav")       # final deliverable stems
        sf.write(p, x.T, SR, subtype="PCM_24")
        paths[name] = p
    if a.mux:
        outp = os.path.join(OUT, f"preview_{a.part}.mp4")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", a.mux, "-i", paths["mix"], "-map", "0:v", "-map", "1:a",
                        "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-shortest", outp], check=True)
        print("wrote", outp)


if __name__ == "__main__":
    main()
