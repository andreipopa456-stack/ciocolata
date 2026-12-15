"""Procedural music, synthesized from scratch: plucked strings (Karplus–Strong), mallets, felt piano,
pan flute, bass and hand percussion, arranged by simple seeded composers, one style per place."""
import math
import numpy as np
from scipy import signal
from .sound import SR, N, tvec, white, bp, lp, hp, rng, pan, simple_reverb, norm_rms, fade

A4 = 440.0


def hz(m):
    return A4 * 2 ** ((m - 69) / 12)


# ---------------------------------------------------------------- instruments (mono)
def ks(f, d, decay=1.5, bright=0.6, seed=0):
    """Karplus–Strong plucked string with fractional-delay tuning."""
    P = SR / f
    L = int(P - 0.6)
    D = P - 0.5 - L
    c = (1 - D) / (1 + D)
    g = 10 ** (-3 / (decay * f))
    n = N(d)
    x = np.zeros(n)
    exc = rng(seed).uniform(-1, 1, 4 * L)
    fc = min(SR / 2.5, f * (1.5 + 14 * bright ** 2))
    pp = math.exp(-2 * math.pi * fc / SR)
    exc = signal.lfilter([1 - pp], [1, -pp], signal.lfilter([1 - pp], [1, -pp], exc))[-L:]
    exc = exc - exc.mean()
    x[:L] = exc / (np.abs(exc).max() + 1e-9)
    b = [1, c]
    a = np.zeros(L + 3)
    a[0], a[1] = 1, c
    a[L] += -g / 2 * c
    a[L + 1] += -g / 2 * (1 + c)
    a[L + 2] += -g / 2
    y = signal.lfilter(b, a, x)
    y = signal.lfilter([1, -0.995], [1], y)        # remove DC
    return fade(y.astype(np.float32), 0.001, 0.03)


def mallet(f, d, ratios=(1, 3.93, 9.2), amps=(1, 0.25, 0.06), decs=(0.6, 0.18, 0.06)):
    n = N(d)
    t = tvec(n)
    y = np.zeros(n, np.float32)
    for r, a, de in zip(ratios, amps, decs):
        if f * r < SR / 2.2:
            y += a * np.sin(2 * np.pi * f * r * t) * np.exp(-t / (de * (440 / f) ** 0.3))
    y *= np.minimum(1, t / 0.002)
    return fade(y, 0.0, 0.02)


def marimba(f, d=1.0):
    return mallet(f, d, (1, 3.93, 9.2), (1, 0.3, 0.05), (0.5, 0.12, 0.04))


def glock(f, d=1.6):
    return mallet(f, d, (1, 2.76, 5.4, 8.9), (1, 0.4, 0.2, 0.08), (1.0, 0.4, 0.2, 0.1))


def kalimba(f, d=1.2):
    return mallet(f, d, (1, 5.4, 8.1), (1, 0.2, 0.08), (0.8, 0.12, 0.05))


def felt_piano(f, d=1.6, vel=0.8):
    n = N(d)
    t = tvec(n)
    y = np.zeros(n, np.float32)
    for k in range(1, 7):
        fk = f * k * (1 + 0.0004 * k * k)
        if fk > SR / 2.3:
            break
        dec = 1.4 * (220 / f) ** 0.35 / k ** 0.7
        y += (vel ** (k * 0.5)) / k ** 1.3 * np.sin(2 * np.pi * fk * t + k) * np.exp(-t / dec)
    hammer = lp(white(0.03, int(f)), 1200) * np.exp(-tvec(N(0.03)) * 120) * 0.15
    y[:len(hammer)] += hammer
    y *= np.minimum(1, t / 0.004)
    return lp(fade(y, 0, 0.08), 3500)


def pan_flute(f, d, seed=0, vib=1.0):
    n = N(d)
    t = tvec(n)
    vibr = 1 + 0.006 * vib * np.sin(2 * np.pi * 5.2 * t) * np.clip((t - 0.18) / 0.25, 0, 1)
    ph = 2 * np.pi * np.cumsum(f * vibr) / SR
    y = np.sin(ph) + 0.18 * np.sin(2 * ph) + 0.05 * np.sin(3 * ph)
    breath = bp(white(d, seed), f * 0.8, f * 3.5) * 0.35
    chiff = bp(white(0.06, seed + 1), 1500, 6000) * np.exp(-tvec(N(0.06)) * 60) * 0.8
    y = y + breath
    y[:len(chiff)] += chiff
    a, r = 0.05, min(0.15, d * 0.3)
    e = np.clip(t / a, 0, 1) * np.clip((d - t) / r, 0, 1)
    return (y * e).astype(np.float32)


def bass(f, d, pluck=True):
    n = N(d)
    t = tvec(n)
    y = np.sin(2 * np.pi * f * t) + 0.25 * np.sin(4 * np.pi * f * t) + 0.08 * np.sin(6 * np.pi * f * t)
    e = np.exp(-t / 0.45) if pluck else np.ones(n)
    y = np.tanh(1.4 * y * e) * np.minimum(1, t / 0.006)
    return fade(y.astype(np.float32), 0, 0.05)


def pizz(f, d=0.5):
    return ks(f, d, decay=0.35, bright=0.3, seed=int(f))


def pad(fs, d, seed=0):
    n = N(d)
    t = tvec(n)
    y = np.zeros(n, np.float32)
    r = rng(seed)
    for f in fs:
        for det in (-0.004, 0.0, 0.005):
            ph = r.uniform(0, 1)
            saw = 2 * ((f * (1 + det) * t + ph) % 1) - 1
            y += saw.astype(np.float32)
    y = lp(y, 1400, 2)
    e = np.clip(t / 0.6, 0, 1) * np.clip((d - t) / 0.8, 0, 1)
    return (y * e / (len(fs) * 3)).astype(np.float32)


# percussion
def drum(f0, d=0.4, drop=0.6, dec=0.12, noise=0.2, nb=(200, 2000), seed=0):
    n = N(d)
    t = tvec(n)
    fr = f0 * (1 + drop * np.exp(-t * 35))
    y = np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t / dec)
    y += noise * bp(white(d, seed), *nb) * np.exp(-t * 60)
    return y.astype(np.float32)


def djembe(kind, seed=0):
    if kind == "B":
        return drum(75, 0.45, 0.8, 0.14, 0.15, (100, 800), seed)
    if kind == "T":
        return drum(260, 0.3, 0.2, 0.07, 0.35, (400, 3000), seed) + 0.4 * drum(390, 0.3, 0.1, 0.05, 0, seed=seed)
    return drum(420, 0.25, 0.1, 0.03, 1.0, (1200, 6000), seed)          # slap


def shaker(seed=0, d=0.09, acc=1.0):
    t = tvec(N(d))
    e = np.minimum(1, t / 0.015) * np.exp(-t * 45)
    return (hp(white(d, seed), 5000) * e * acc).astype(np.float32)


def bell(f=900, seed=0):
    """iron double-bell style hit."""
    t = tvec(N(0.5))
    y = (np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * f * 2.7 * t) + 0.3 * np.sin(2 * np.pi * f * 4.1 * t))
    return (y * np.exp(-t * 14) * np.minimum(1, t / 0.001)).astype(np.float32)


def bombo(seed=0):
    return drum(62, 0.6, 0.5, 0.2, 0.25, (80, 600), seed)


def rim(seed=0):
    return drum(1700, 0.08, 0.0, 0.012, 0.5, (2000, 8000), seed)


# ---------------------------------------------------------------- arranging
class Score:
    def __init__(self, d, bpm):
        self.n = N(d) + N(4)
        self.buf = np.zeros((2, self.n), np.float32)
        self.beat = 60.0 / bpm
        self.d = d

    def add(self, x, t, gain=1.0, p=0.0, rnd=None):
        if rnd is not None:
            t += rnd.normal(0, 0.006)               # tiny humanisation
            gain *= rnd.uniform(0.85, 1.05)
        o = N(max(0, t))
        if o >= self.n:
            return
        L = min(len(x), self.n - o)
        st = pan(x[:L], p) * gain
        self.buf[:, o:o + L] += st

    def out(self, reverb=0.3, room=0.5):
        y = simple_reverb(self.buf, room, reverb)
        y = y[:, :N(self.d)]
        y[0] = fade(y[0], 1.0, 2.0)
        y[1] = fade(y[1], 1.0, 2.0)
        return norm_rms(y, 0.1)


SCALES = {"major": [0, 2, 4, 5, 7, 9, 11], "minor": [0, 2, 3, 5, 7, 8, 10]}


def chord_notes(root, deg, scale, n=3):
    sc = SCALES[scale]
    out = []
    for k in range(n):
        i = deg + 2 * k
        out.append(root + sc[i % 7] + 12 * (i // 7))
    return out


def motif(r, length_beats=8, step=0.5, density=0.6):
    """rhythm/contour motif: list of (beat, dur, scale-step offset)."""
    notes, b, pos = [], 0.0, 0
    while b < length_beats - 0.01:
        if r.random() < density or b == 0:
            dur = r.choice([step, step, 2 * step, 3 * step])
            pos += int(r.choice([-2, -1, -1, 0, 1, 1, 2]))
            pos = max(-3, min(5, pos))
            notes.append((b, min(dur, length_beats - b), pos))
            b += dur
        else:
            b += step
    return notes


def pent_note(root, deg_base, off, minor=False):
    pent = [0, 3, 5, 7, 10] if minor else [0, 2, 4, 7, 9]
    i = deg_base + off
    return root + pent[i % 5] + 12 * (i // 5)


def style_romania(d, seed=1, variant="warm"):
    """playful and warm: felt piano broken chords, pizzicato bass, glockenspiel tune, soft shaker."""
    r = rng(seed)
    bpm = 100 if variant == "warm" else 96
    S = Score(d, bpm)
    b = S.beat
    root = 65                                    # F
    prog = [0, 5, 3, 4] if variant == "warm" else [0, 4, 5, 3]
    mot = motif(r, 8, 0.5, 0.55)
    mot2 = motif(r, 8, 0.5, 0.5)
    bar, t = 0, 0.0
    while t < d:
        deg = prog[bar % 4]
        ch = chord_notes(root - 12, deg, "major", 3)
        section = (bar // 8) % 2
        # broken chord, eighths
        pat = [0, 1, 2, 1, 0, 2, 1, 2] if variant == "warm" else [0, 2, 1, 2, 0, 2, 1, 2]
        for k, idx in enumerate(pat):
            if variant != "warm":
                S.add(marimba(hz(ch[idx] + 12), 0.8), t + k * b / 2, 0.38, -0.3, r)
            else:
                S.add(felt_piano(hz(ch[idx] + 12), 1.4, 0.6), t + k * b / 2, 0.42, -0.25, r)
        # bass on 1 and 3
        S.add(pizz(hz(ch[0] - 12), 0.8), t, 0.9, 0.0, r)
        S.add(pizz(hz(ch[0] - 12 + (7 if bar % 2 else 0)), 0.8), t + 2 * b, 0.7, 0.0, r)
        # shaker on off-beats in section 1
        if section == 1 or variant != "warm":
            for k in range(8):
                S.add(shaker(int(r.integers(1e6)), acc=1.0 if k % 2 else 0.5), t + k * b / 2, 0.25, 0.4, r)
        # tune every other 2-bar phrase
        if bar % 4 in (0, 1) and (bar // 4) % 2 == 0:
            m = mot if section == 0 else mot2
            for bb, dd, off in m:
                if bar % 4 == 0 and bb >= 4 or bar % 4 == 1 and bb < 4:
                    continue
                st = bb - (0 if bar % 4 == 0 else 4)
                S.add(glock(hz(pent_note(root + 12, 2 + deg % 3, off))), t + st * b, 0.33, 0.3, r)
        t += 4 * b
        bar += 1
    return S.out(0.28, 0.5)


def style_ghana(d, seed=2):
    """light highlife feel: interlocking plucked guitars, bass, bell, shaker and djembe; kalimba tune."""
    r = rng(seed)
    S = Score(d, 112)
    b = S.beat
    root = 67                                    # G
    prog = [0, 3, 4, 0, 0, 3, 4, 4]
    mot = motif(r, 8, 0.5, 0.6)
    bar, t = 0, 0.0
    bell_pat = [0, 1.0, 1.5, 2.5, 3.0]           # simple clave-like bell figure
    while t < d:
        deg = prog[bar % 8]
        ch = chord_notes(root - 12, deg, "major", 3)
        sec = (bar // 8) % 2
        # guitar 1: arpeggio in 16ths-ish eighths, high register
        g1 = [2, 1, 0, 1, 2, 1, 0, 2]
        for k, idx in enumerate(g1):
            S.add(ks(hz(ch[idx] + 12), 0.6, decay=0.5, bright=0.7, seed=int(r.integers(1e6))), t + k * b / 2, 0.34, -0.45, r)
        # guitar 2: off-beat double stops
        for k in (1, 3, 5, 7):
            for j, idx in enumerate((0, 2)):
                S.add(ks(hz(ch[idx] + 24), 0.35, decay=0.25, bright=0.8, seed=int(r.integers(1e6))),
                      t + k * b / 2 + j * 0.012, 0.22, 0.45, r)
        # bass: 1, 2&, 3&
        for bb, note in ((0, ch[0]), (1.5, ch[0]), (2.5, ch[1]), (3.5, ch[2])):
            S.add(bass(hz(note - 12), 0.4), t + bb * b, 0.55, 0, r)
        # percussion
        for bb in bell_pat:
            S.add(bell(1100 if bb % 1 == 0 else 950, 0), t + bb * b, 0.12, 0.6, r)
        for k in range(8):
            S.add(shaker(int(r.integers(1e6)), acc=1.0 if k % 2 else 0.6), t + k * b / 2, 0.22, -0.3, r)
        for bb, kind in ((0, "B"), (1, "T"), (1.5, "T"), (2, "B"), (2.5, "S"), (3, "T"), (3.5, "S")):
            S.add(djembe(kind, int(r.integers(1e6))), t + bb * b, 0.5 if kind == "B" else 0.3, 0.15, r)
        # kalimba tune on alternate sections
        if sec == 1 and bar % 2 == 0:
            for bb, dd, off in mot:
                S.add(kalimba(hz(pent_note(root + 12, 1, off))), t + bb * b, 0.32, 0.2, r)
        t += 4 * b
        bar += 1
    return S.out(0.22, 0.4)


def style_ecuador(d, seed=3, soft=False):
    """Andean feel: pan flute melody, strummed small guitar (charango-like), guitar bass, bombo, shaker."""
    r = rng(seed)
    S = Score(d, 90)
    b = S.beat
    root = 69 - 12                               # A minor
    prog = [0, 2, 6, 0, 0, 3, 4, 0]               # Am C G Am | Am Dm E(m) Am
    mot = motif(r, 8, 0.5, 0.65)
    mot2 = motif(r, 8, 0.5, 0.6)
    bar, t = 0, 0.0
    while t < d:
        deg = prog[bar % 8]
        ch = chord_notes(root, deg, "minor", 3)
        if deg == 4:
            ch[1] += 1                             # major V (E) for an Andean cadence
        sec = (bar // 8) % 2
        # charango strums: down on 1, 2&, 3, 4& (huayno-like)
        if not soft:
            for bb, dn in ((0, 1), (1, 0), (1.5, 1), (2, 1), (3, 0), (3.5, 1)):
                notes = [ch[0] + 12, ch[1] + 12, ch[2] + 12, ch[0] + 24]
                if not dn:
                    notes = notes[::-1]
                for j, m in enumerate(notes):
                    S.add(ks(hz(m), 0.5, decay=0.35, bright=0.85, seed=int(r.integers(1e6))), t + bb * b + j * 0.011,
                          0.17, 0.4, r)
        # guitar bass line
        for bb, m in ((0, ch[0] - 12), (1.5, ch[2] - 24), (2, ch[0] - 12), (3, ch[1] - 12)):
            S.add(ks(hz(m), 1.0, decay=1.0, bright=0.4, seed=int(r.integers(1e6))), t + bb * b, 0.5 if not soft else 0.35,
                  -0.2, r)
        # bombo + shaker
        if not soft:
            S.add(bombo(int(r.integers(1e6))), t, 0.55, 0, r)
            S.add(bombo(int(r.integers(1e6))), t + 1.5 * b, 0.4, 0, r)
            for k in range(8):
                S.add(shaker(int(r.integers(1e6)), acc=1.0 if k % 2 else 0.5), t + k * b / 2, 0.18, -0.5, r)
        else:
            S.add(bombo(int(r.integers(1e6))), t, 0.3, 0, r)
        # pan flute melody (every other 8-bar section plays both phrases)
        if (sec == 0 and bar % 4 < 2) or (sec == 1 and bar % 2 == 0):
            m = mot if sec == 0 else mot2
            half = bar % 2
            for bb, dd, off in m:
                if half == 0 and bb >= 4 or half == 1 and bb < 4:
                    continue
                st = bb - 4 * half
                S.add(pan_flute(hz(pent_note(root + 12, 1, off, minor=True)), dd * b * 0.95 + 0.05,
                                int(r.integers(1e6))), t + st * b, 0.28, -0.15, r)
        t += 4 * b
        bar += 1
    return S.out(0.35, 0.7)


def style_factory(d, seed=11):
    """curious and rhythmic: pizzicato ostinato, staccato marimba, clockwork rim ticks, walking bass (D dorian)."""
    r = rng(seed)
    S = Score(d, 108)
    b = S.beat
    root = 62                                     # D
    dor = [0, 2, 3, 5, 7, 9, 10]
    prog = [0, 3, 0, 4, 5, 3, 6, 4]               # i – IV – i – v – VI – IV – VII – v (dorian colours)
    mot = motif(r, 8, 0.5, 0.6)
    bar, t = 0, 0.0
    while t < d:
        deg = prog[bar % 8]
        ch = [root - 12 + dor[(deg + 2 * k) % 7] + 12 * ((deg + 2 * k) // 7) for k in range(3)]
        # pizzicato ostinato in eighths (the "machine")
        pat = [0, 2, 1, 2, 0, 2, 1, 2]
        for k, idx in enumerate(pat):
            S.add(pizz(hz(ch[idx] + 12), 0.4), t + k * b / 2, 0.42 if k % 2 == 0 else 0.3, -0.3, r)
        # walking bass in quarters
        for k in range(4):
            note = ch[0] - 12 + (0, 7, 3, 5)[k]
            S.add(bass(hz(note), b * 0.9), t + k * b, 0.75, 0.0, r)
        # clockwork ticks on 16ths, accent on beats
        for k in range(16):
            S.add(rim(int(r.integers(1e6))), t + k * b / 4, 0.16 if k % 4 else 0.3, 0.35, r)
        # curious marimba tune on alternate 2-bar phrases
        if (bar // 2) % 2 == 1:
            for bb, dd, off in mot:
                if (bar % 2 == 0 and bb >= 4) or (bar % 2 == 1 and bb < 4):
                    continue
                st = bb - (0 if bar % 2 == 0 else 4)
                i = 4 + off + deg % 3
                S.add(marimba(hz(root + 12 + dor[i % 7] + 12 * (i // 7)), 0.6), t + st * b, 0.36, 0.25, r)
        # glock sparkle at the top of every 8 bars
        if bar % 8 == 0:
            S.add(glock(hz(root + 24 + 7)), t, 0.25, 0.4, r)
        t += 4 * b
        bar += 1
    return S.out(0.22, 0.45)


def style_gentle(d, seed=21):
    """soft thinking music for the recap pauses: warm pad + slow kalimba."""
    r = rng(seed)
    S = Score(d, 72)
    b = S.beat
    root = 60
    prog = [0, 5, 3, 4]
    bar, t = 0, 0.0
    while t < d:
        deg = prog[bar % 4]
        ch = chord_notes(root - 12, deg, "major", 3)
        S.add(pad([hz(n) for n in ch], 4 * b + 1.0, int(r.integers(1e6))), t, 0.3, 0.0, r)
        for k in range(4):
            S.add(kalimba(hz(pent_note(root + 12, deg % 3, (k * 2 + bar) % 5)), 1.6), t + k * b, 0.3, 0.2 * (k - 1.5), r)
        t += 4 * b
        bar += 1
    return S.out(0.35, 0.6)


STYLES = {
    "romania": lambda d: style_romania(d, 1, "warm"),
    "explore": lambda d: style_romania(d, 5, "explore"),
    "ghana": lambda d: style_ghana(d, 2),
    "ecuador": lambda d: style_ecuador(d, 3),
    "andes_soft": lambda d: style_ecuador(d, 7, soft=True),
    "factory": lambda d: style_factory(d, 11),
    "factory_soft": lambda d: style_factory(d, 13),
    "gentle": lambda d: style_gentle(d, 21),
    "finale": lambda d: style_romania(d, 31, "warm"),
}


def render(style, d):
    return STYLES[style](d)
