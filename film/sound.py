"""Procedural sound: every effect, ambience and music cue is synthesized here with numpy/scipy.
No samples, no external libraries or services. Mono generators return float32 arrays at SR."""
import math
import numpy as np
from scipy import signal

SR = 48000


def N(d):
    return max(1, int(round(d * SR)))


def rng(seed):
    return np.random.default_rng(seed)


# ---------------------------------------------------------------- basic helpers
def white(d, seed=0):
    return rng(seed).standard_normal(N(d)).astype(np.float32)


def colored(d, slope_db=-3.0, seed=0):
    """noise with a spectral slope of slope_db per octave (−3 pink, −6 brown)."""
    n = N(d)
    X = np.fft.rfft(rng(seed).standard_normal(n))
    f = np.fft.rfftfreq(n, 1 / SR)
    f[0] = f[1]
    X *= (f / 1000.0) ** (slope_db / 6.02)
    y = np.fft.irfft(X, n)
    return (y / (np.std(y) + 1e-9)).astype(np.float32)


def bp(x, f1, f2, order=2):
    sos = signal.butter(order, [max(20, f1), min(SR / 2 - 100, f2)], "bandpass", fs=SR, output="sos")
    return signal.sosfilt(sos, x).astype(np.float32)


def lp(x, f, order=2):
    sos = signal.butter(order, min(f, SR / 2 - 100), "lowpass", fs=SR, output="sos")
    return signal.sosfilt(sos, x).astype(np.float32)


def hp(x, f, order=2):
    sos = signal.butter(order, f, "highpass", fs=SR, output="sos")
    return signal.sosfilt(sos, x).astype(np.float32)


def reson(x, f, q):
    b, a = signal.iirpeak(f, q, fs=SR)
    return signal.lfilter(b, a, x).astype(np.float32)


def tvec(n):
    return np.arange(n, dtype=np.float32) / SR


def env_ad(n, a, d, curve=4.0):
    """attack (linear) then exponential-ish decay over the rest; a, d in seconds."""
    t = tvec(n)
    e = np.where(t < a, t / max(a, 1e-4), np.exp(-(t - a) / max(d, 1e-4) * 1.0))
    return e.astype(np.float32)


def fade(x, fi=0.01, fo=0.01):
    x = x.copy()
    a, b = N(fi), N(fo)
    a, b = min(a, len(x) // 2), min(b, len(x) // 2)
    if a > 0:
        x[:a] *= np.linspace(0, 1, a)
    if b > 0:
        x[-b:] *= np.linspace(1, 0, b)
    return x


def smooth_lfo(d, rate, seed=0, depth=1.0):
    """slow random modulation 0..1 (smoothed random walk)."""
    n = N(d)
    k = max(4, int(d * rate) + 4)
    pts = rng(seed).random(k)
    xs = np.linspace(0, n, k)
    y = np.interp(np.arange(n), xs, pts)
    y = lp(y.astype(np.float32) - 0.5, max(0.5, rate * 2), 1) + 0.5
    return np.clip(1 - depth + depth * y, 0, 1.5).astype(np.float32)


def stft_shape(x, gain_fn):
    """time-varying spectral shaping: gain_fn(freqs, times) -> array (F, T)."""
    f, t, Z = signal.stft(x, SR, nperseg=1024, noverlap=768)
    Z *= gain_fn(f[:, None], t[None, :])
    _, y = signal.istft(Z, SR, nperseg=1024, noverlap=768)
    return y[:len(x)].astype(np.float32)


def norm_rms(x, target=0.1):
    nz = np.abs(x) > 1e-5
    r = np.sqrt(np.mean(x[nz] ** 2)) if nz.any() else 1.0
    return (x * (target / (r + 1e-9))).astype(np.float32)


def norm_peak(x, p=0.9):
    m = np.max(np.abs(x)) + 1e-9
    return (x * (p / m)).astype(np.float32)


def pan(x, p=0.0):
    """p in -1..1, equal-power; returns (2, n)."""
    a = (p + 1) * math.pi / 4
    return np.vstack([x * math.cos(a), x * math.sin(a)]).astype(np.float32)


def stereo_wide(x, seed=0, ms=12):
    """pseudo-stereo by small decorrelating delay."""
    d = N(ms / 1000)
    l = x
    r = np.concatenate([np.zeros(d, np.float32), x[:-d]]) if d < len(x) else x
    r = 0.6 * r + 0.4 * x
    return np.vstack([l, r]).astype(np.float32)


def loop_to(x, d, xf=1.0):
    """tile a (2,n) or (n,) loop to duration d with crossfades."""
    st = x.ndim == 2
    if not st:
        x = x[None, :]
    n, m, c = N(d), x.shape[1], N(xf)
    out = np.zeros((x.shape[0], n), np.float32)
    pos = 0
    ramp_in = np.linspace(0, 1, c, dtype=np.float32)
    while pos < n:
        seg = x.copy()
        if pos > 0:
            seg[:, :c] *= ramp_in
        seg[:, -c:] *= ramp_in[::-1]
        L = min(m, n - pos)
        out[:, pos:pos + L] += seg[:, :L]
        pos += m - c
    return out if st else out[0]


def simple_reverb(x, room=0.5, wet=0.25, seed=5):
    """stereo convolution reverb with a synthetic exponentially decaying noise IR."""
    d = 0.4 + 1.8 * room
    n = N(d)
    r = rng(seed)
    t = tvec(n)
    ir = np.vstack([r.standard_normal(n), r.standard_normal(n)]).astype(np.float32) * np.exp(-t * 6.9 / d)
    ir = np.vstack([lp(ir[0], 5000), lp(ir[1], 5000)])
    ir /= np.sqrt(np.sum(ir ** 2, axis=1, keepdims=True)) + 1e-9
    if x.ndim == 1:
        x = np.vstack([x, x])
    y = np.vstack([signal.fftconvolve(x[0], ir[0])[:x.shape[1]], signal.fftconvolve(x[1], ir[1])[:x.shape[1]]])
    return ((1 - wet) * x + wet * y).astype(np.float32)


# ---------------------------------------------------------------- effects
def sfx_rustle(d=1.2, seed=1, density=60):
    """plastic/foil wrapper or paper crackle."""
    r = rng(seed)
    n = N(d)
    imp = np.zeros(n, np.float32)
    k = int(density * d)
    pos = r.integers(0, n, k)
    imp[pos] = r.uniform(0.2, 1.0, k) * r.choice([-1, 1], k)
    grain = hp(white(0.006, seed + 1), 2500) * np.exp(-np.linspace(0, 6, N(0.006)))
    y = signal.fftconvolve(imp, grain)[:n]
    y += 0.15 * bp(white(d, seed + 2), 2000, 9000)
    y *= smooth_lfo(d, 6, seed + 3, 0.8)
    return fade(norm_rms(y), 0.02, 0.1)


def sfx_snap(seed=2):
    """chocolate bar snapping."""
    n = N(0.35)
    t = tvec(n)
    click = hp(white(0.35, seed), 3000) * np.exp(-t * 400)
    body = (np.sin(2 * np.pi * 1850 * t) * 0.5 + np.sin(2 * np.pi * 2700 * t) * 0.35) * np.exp(-t * 90)
    thump = np.sin(2 * np.pi * 180 * t) * np.exp(-t * 40) * 0.4
    y = click * 1.2 + body + thump
    y[N(0.012):] += 0.5 * (hp(white(0.35, seed + 1), 2500) * np.exp(-t * 300))[:n - N(0.012)]
    return norm_rms(y)


def sfx_page(seed=3, d=0.45):
    """journal page turning: swish sweeping up, then a soft flap."""
    x = white(d, seed)
    T = d

    def g(f, t):
        fc = 700 + 2600 * np.clip(t / T, 0, 1)
        return np.exp(-((np.log(f + 1) - np.log(fc)) ** 2) / 0.6) * np.sin(np.pi * np.clip(t / T, 0, 1)) ** 1.5
    y = stft_shape(x, g)
    n = len(y)
    flap = lp(white(0.08, seed + 1), 1800) * np.exp(-tvec(N(0.08)) * 50)
    y[n - len(flap):] += flap * 1.4
    y += 0.4 * sfx_rustle(d, seed + 5, 30)[:n]
    return fade(norm_rms(y), 0.01, 0.05)


def sfx_whoosh(d=0.9, seed=4, f0=300, f1=2200, f2=500):
    x = colored(d, -2, seed)
    T = d

    def g(f, t):
        u = np.clip(t / T, 0, 1)
        fc = np.where(u < 0.55, f0 + (f1 - f0) * (u / 0.55), f1 + (f2 - f1) * ((u - 0.55) / 0.45))
        return np.exp(-((np.log(f + 1) - np.log(fc)) ** 2) / 0.35) * np.sin(np.pi * u) ** 2
    return fade(norm_rms(stft_shape(x, g)), 0.02, 0.05)


def sfx_pop(seed=5, f=700):
    """soft bubbly pop for labels and thought bubbles."""
    n = N(0.16)
    t = tvec(n)
    fr = f * (1 + 0.9 * np.exp(-t * 60))
    ph = 2 * np.pi * np.cumsum(fr) / SR
    y = np.sin(ph) * np.exp(-t * 35) * np.minimum(1, t / 0.003)
    return norm_rms(y.astype(np.float32))


def sfx_ding(f=1318.5, seed=6, d=2.6):
    """soft bell (recap questions)."""
    n = N(d)
    t = tvec(n)
    y = np.zeros(n, np.float32)
    for ratio, amp, dec in ((1.0, 1.0, 1.3), (2.0, 0.35, 0.9), (2.76, 0.25, 0.6), (5.4, 0.1, 0.25), (0.5, 0.2, 1.6)):
        y += amp * np.sin(2 * np.pi * f * ratio * t) * np.exp(-t / dec)
    y *= np.minimum(1, t / 0.004)
    return norm_rms(y)


def sfx_chime(seed=7, d=2.0, base=1046.5):
    """magical sparkle: quick rising bell arpeggio."""
    out = np.zeros(N(d), np.float32)
    for i, m in enumerate((0, 4, 7, 12, 16)):
        s = sfx_ding(base * 2 ** (m / 12), d=d - i * 0.07) * (0.8 - i * 0.08)
        o = N(i * 0.07)
        out[o:o + len(s)] += s[:len(out) - o]
    return norm_rms(out)


def sfx_stamp(seed=8):
    """rubber passport stamp hitting paper on a table."""
    n = N(0.5)
    t = tvec(n)
    fr = 95 * (1 + 0.8 * np.exp(-t * 40))
    thump = np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 18)
    slap = bp(white(0.5, seed), 300, 3000) * np.exp(-t * 70)
    knock = np.sin(2 * np.pi * 420 * t) * np.exp(-t * 60) * 0.3
    return norm_rms((thump * 1.2 + slap * 0.8 + knock).astype(np.float32))


def sfx_globe_spin(d=2.5, seed=9, rate=5.0):
    x = colored(d, -4, seed)
    t = tvec(len(x))
    rate_t = rate * (1 - 0.6 * t / d)
    mod = 0.6 + 0.4 * np.sin(2 * np.pi * np.cumsum(rate_t) / SR)
    y = bp(x, 150, 1400) * mod
    y += 0.3 * np.sin(2 * np.pi * 210 * t + 3 * np.sin(2 * np.pi * np.cumsum(rate_t) / SR)) * 0.3
    y *= np.minimum(1, t / 0.15) * np.exp(-np.maximum(0, t - d * 0.5) / (d * 0.3))
    return fade(norm_rms(y), 0.05, 0.2)


def sfx_unfold(seed=10, d=1.1):
    y = sfx_rustle(d, seed, 90) * 0.7 + 0.6 * sfx_whoosh(d, seed + 1, 400, 1500, 600)[:N(d)]
    return norm_rms(y)


def sfx_pencil(d=1.6, seed=11):
    """pencil drawing a line on paper."""
    x = bp(white(d, seed), 1800, 7000)
    t = tvec(len(x))
    stroke_mod = 0.7 + 0.3 * np.sin(2 * np.pi * 9 * t) ** 2
    grain = smooth_lfo(d, 40, seed + 1, 0.6)
    return fade(norm_rms(x * stroke_mod * grain), 0.05, 0.1)


def sfx_tick(seed=12):
    n = N(0.05)
    t = tvec(n)
    y = np.sin(2 * np.pi * 2400 * t) * np.exp(-t * 180) + hp(white(0.05, seed), 4000) * np.exp(-t * 400) * 0.5
    return norm_rms(y.astype(np.float32))


def sfx_zip(d=0.6, seed=13):
    """backpack zip."""
    n = N(d)
    imp = np.zeros(n, np.float32)
    t = tvec(n)
    rate = 60 + 90 * t / d
    ph = np.cumsum(rate) / SR
    idx = np.where(np.diff(np.floor(ph)) > 0)[0]
    imp[idx] = 1
    grain = bp(white(0.008, seed), 1500, 6000) * np.exp(-np.linspace(0, 5, N(0.008)))
    y = signal.fftconvolve(imp, grain)[:n] + 0.2 * bp(white(d, seed + 1), 2000, 5000)
    return fade(norm_rms(y), 0.02, 0.05)


def sfx_flag(d=3.0, seed=14):
    """cloth flapping in the wind."""
    x = bp(colored(d, -3, seed), 200, 2500)
    t = tvec(len(x))
    flap = np.abs(np.sin(2 * np.pi * 2.7 * t + 2 * np.sin(2 * np.pi * 0.4 * t))) ** 3
    return fade(norm_rms(x * (0.3 + flap) * smooth_lfo(d, 1.5, seed, 0.5)), 0.3, 0.3)


def sfx_knock(seed=15, f=380):
    """wooden knock (loom beater, clack)."""
    n = N(0.18)
    t = tvec(n)
    y = (np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * f * 2.3 * t)) * np.exp(-t * 45)
    y += bp(white(0.18, seed), 800, 4000) * np.exp(-t * 120) * 0.6
    return norm_rms(y.astype(np.float32))


def sfx_ball(seed=16):
    """football bouncing on hard ground."""
    n = N(0.25)
    t = tvec(n)
    fr = 130 * (1 + 0.5 * np.exp(-t * 50))
    y = np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 28)
    y += bp(white(0.25, seed), 400, 2500) * np.exp(-t * 90) * 0.7
    return norm_rms(y.astype(np.float32))


def sfx_rope(seed=17):
    """skipping rope slapping the ground."""
    n = N(0.12)
    t = tvec(n)
    y = bp(white(0.12, seed), 600, 5000) * np.exp(-t * 70)
    return norm_rms(y)


def sfx_pour(d=1.5, seed=18):
    """thick liquid pouring with bubbles."""
    base = lp(colored(d, -3, seed), 1200) * smooth_lfo(d, 12, seed, 0.6)
    r = rng(seed + 1)
    n = N(d)
    y = base * 0.5
    for _ in range(int(d * 25)):
        o = r.integers(0, n - N(0.06))
        f = r.uniform(300, 900)
        tt = tvec(N(0.06))
        b = np.sin(2 * np.pi * f * (1 + 2.5 * tt) * tt) * np.exp(-tt * 70)
        y[o:o + len(b)] += b * r.uniform(0.2, 0.6)
    return fade(norm_rms(y), 0.1, 0.25)


def sfx_beans(d=1.0, seed=19):
    """handful of dry cocoa beans clattering."""
    r = rng(seed)
    n = N(d)
    y = np.zeros(n, np.float32)
    for k in range(int(40 * d)):
        o = int(n * (r.random() ** 1.6) * 0.9)
        f = r.uniform(1400, 3200)
        tt = tvec(N(0.03))
        b = np.sin(2 * np.pi * f * tt) * np.exp(-tt * 200) + bp(white(0.03, seed + k), 2000, 8000) * np.exp(-tt * 300)
        y[o:o + len(b)] += b * r.uniform(0.3, 1)
    return fade(norm_rms(y), 0.002, 0.1)


def sfx_plop(seed=20, f=600):
    """sugar cube dropping into a drink."""
    n = N(0.3)
    t = tvec(n)
    fr = f * (1 + 1.5 * t / 0.3)
    y = np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 25) * np.minimum(1, t / 0.002)
    y += lp(white(0.3, seed), 1500) * np.exp(-t * 60) * 0.5
    return norm_rms(y.astype(np.float32))


def sfx_hum_buzz(d=1.2, seed=21, f=48):
    """hummingbird wings."""
    t = tvec(N(d))
    y = np.sin(2 * np.pi * f * t) * (0.6 + 0.4 * np.sin(2 * np.pi * f * 2 * t)) + 0.3 * bp(white(d, seed), 100, 600)
    return fade(norm_rms(lp(y.astype(np.float32), 900)), 0.15, 0.3)


def sfx_creak(d=1.2, seed=22):
    """wooden ship creak."""
    t = tvec(N(d))
    rate = 40 + 25 * np.sin(2 * np.pi * 0.7 * t)
    pulses = (np.sin(2 * np.pi * np.cumsum(rate) / SR) > 0.97).astype(np.float32)
    y = reson(pulses, 520, 6) + reson(pulses, 1100, 8) * 0.5
    return fade(norm_rms(y * np.sin(np.pi * t / d)), 0.05, 0.1)


# ---------------------------------------------------------------- part II effects (plantation → port)
def sfx_chop(seed=200):
    """machete cutting a pod stalk: swish + woody thunk + crack."""
    n = N(0.6)
    t = tvec(n)
    sw = sfx_whoosh(0.25, seed, 600, 3000, 1500)[:N(0.25)] * 0.5
    y = np.zeros(n, np.float32)
    y[:len(sw)] += sw
    o = N(0.2)
    tt = t[:n - o]
    thunk = (np.sin(2 * np.pi * 240 * tt) + 0.6 * np.sin(2 * np.pi * 410 * tt)) * np.exp(-tt * 30)
    crack = hp(white(0.4, seed + 1), 1800)[:len(tt)] * np.exp(-tt * 70)
    y[o:] += thunk * 1.2 + crack
    return norm_rms(y)


def sfx_squelch(seed=210, d=0.5):
    """wet pulp scooped from a pod."""
    y = lp(colored(d, -2, seed), 1600) * smooth_lfo(d, 14, seed, 0.9)
    r = rng(seed)
    for _ in range(6):
        o = r.integers(0, N(d) - N(0.05))
        tt = tvec(N(0.05))
        y[o:o + len(tt)] += np.sin(2 * np.pi * r.uniform(200, 500) * (1 + 3 * tt) * tt) * np.exp(-tt * 60)
    return fade(norm_rms(y), 0.02, 0.1)


def sfx_leaves(seed=220, d=1.2):
    """big banana leaves rustling / being laid down."""
    x = bp(colored(d, -2, seed), 500, 4500)
    y = x * smooth_lfo(d, 9, seed + 1, 0.9) + 0.5 * sfx_rustle(d, seed + 2, 25)[:N(d)]
    return fade(norm_rms(lp(y, 5000)), 0.05, 0.25)


def sfx_rake(seed=230, d=2.6):
    """wooden rake turning beans on a drying table: gritty strokes."""
    t = tvec(N(d))
    strokes = np.clip(np.sin(2 * np.pi * 0.95 * t), 0, 1) ** 0.7
    grit = sfx_beans(d, seed) * 0.6 + bp(white(d, seed + 1), 900, 5000) * 0.4
    return fade(norm_rms(grit[:len(t)] * strokes), 0.05, 0.2)


def sfx_sack(seed=240):
    """jute sack of beans dropped on the ground."""
    n = N(0.5)
    t = tvec(n)
    thud = np.sin(2 * np.pi * np.cumsum(70 * (1 + 0.6 * np.exp(-t * 30))) / SR) * np.exp(-t * 16)
    grain = sfx_beans(0.5, seed)[:n] * np.exp(-t * 8) * 0.35
    cloth = bp(white(0.5, seed + 1), 300, 2500) * np.exp(-t * 40) * 0.6
    return norm_rms((thud * 1.4 + grain + cloth).astype(np.float32))


def sfx_truck(seed=250, d=6.0, start=1.0):
    """small diesel truck: starter, idle, then pulls away (fading)."""
    t = tvec(N(d))
    rpm = np.where(t < start, 0.0, 22 + 18 * np.clip((t - start - 0.8) / 2.5, 0, 1))
    ph = np.cumsum(rpm) / SR
    eng = (np.sin(2 * np.pi * ph) + 0.6 * np.sin(4 * np.pi * ph) + 0.4 * np.sign(np.sin(2 * np.pi * ph * 0.5)) * 0.3)
    eng = lp(eng.astype(np.float32) + 0.5 * lp(colored(d, -3, seed), 300) * (rpm > 0), 900)
    crank = np.zeros_like(eng)
    cs = tvec(N(start))
    crank[:len(cs)] = bp(white(start, seed + 1), 200, 1200) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 9 * cs))) * 0.6
    env = np.clip(1.2 - np.clip((t - start - 2.5) / (d - start - 2.5), 0, 1), 0, 1)
    return fade(norm_rms((eng * env + crank).astype(np.float32)), 0.05, 0.5)


def sfx_crane(seed=260, d=3.0):
    """crane winch motor whine with chain clanks."""
    t = tvec(N(d))
    f = 180 + 60 * np.clip(t / 0.6, 0, 1) - 60 * np.clip((t - d + 0.6) / 0.6, 0, 1)
    whine = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.4 * np.sin(2 * np.pi * np.cumsum(f * 3.01) / SR)
    y = lp(whine.astype(np.float32), 1500) * 0.6 + 0.3 * lp(colored(d, -3, seed), 500)
    r = rng(seed)
    for k in range(int(d * 4)):
        o = N(r.uniform(0, d - 0.1))
        y[o:o + N(0.18)] += sfx_knock(seed + k, f=r.uniform(900, 1400))[:N(0.18)][:len(y) - o] * 0.25
    return fade(norm_rms(y), 0.2, 0.4)


def sfx_horn(seed=270, d=2.4):
    """big ship horn: low two-tone blast with room."""
    t = tvec(N(d))
    y = np.zeros_like(t)
    for f, a in ((92.5, 1.0), (138.6, 0.7)):
        for h, ha in ((1, 1.0), (2, 0.5), (3, 0.3), (4, 0.15)):
            y += a * ha * np.sin(2 * np.pi * f * h * t + 0.3 * np.sin(2 * np.pi * 4 * t))
    e = np.clip(t / 0.15, 0, 1) * np.clip((d - t) / 0.5, 0, 1)
    y = lp((y * e).astype(np.float32), 1200)
    return simple_reverb(norm_rms(y), 0.9, 0.35)


def sfx_thunder(seed=280, d=3.5):
    t = tvec(N(d))
    y = lp(colored(d, -6, seed), 250) * np.exp(-t * 1.2) * np.clip(t / 0.08, 0, 1)
    y += lp(sfx_rustle(d, seed + 1, 8), 600) * np.exp(-t * 2) * 0.3
    return fade(norm_rms(y), 0.01, 0.6)


def sfx_hiss(seed=290, d=2.0):
    """soft warm steam/fermentation hiss."""
    y = bp(white(d, seed), 3000, 9000) * smooth_lfo(d, 2, seed, 0.6)
    return fade(norm_rms(y), 0.4, 0.6)


def sfx_bean_pour(seed=300, d=1.8):
    """wet beans poured into a wooden box."""
    y = sfx_beans(d, seed) * 0.6 + sfx_squelch(seed + 1, d) * 0.6 + 0.3 * lp(colored(d, -2, seed + 2), 900)
    return fade(norm_rms(y), 0.05, 0.3)


def sfx_clink(seed=310):
    """coins clinking."""
    r = rng(seed)
    y = np.zeros(N(0.8), np.float32)
    for k in range(4):
        o = N(k * 0.09 + r.uniform(0, 0.03))
        y[o:o + N(0.5)] += mallet(r.uniform(2500, 3600), 0.5)[:N(0.8) - o] if False else bell_tone(r.uniform(2600, 3500), 0.5)[:len(y) - o]
    return norm_rms(y)


def bell_tone(f, d):
    t = tvec(N(d))
    y = np.sin(2 * np.pi * f * t) + 0.4 * np.sin(2 * np.pi * f * 2.7 * t)
    return (y * np.exp(-t * 9) * np.minimum(1, t / 0.001)).astype(np.float32)


# ---------------------------------------------------------------- animal / voice-like sounds
def voice_syllable(f0, d, formants, seed=0, breath=0.08):
    """a tiny unintelligible voiced syllable (for crowds, kids, monkeys): glottal saw + formant resonators."""
    n = N(d)
    t = tvec(n)
    r = rng(seed)
    contour = f0 * (1 + 0.08 * np.sin(2 * np.pi * r.uniform(2, 5) * t) + r.uniform(-0.15, 0.15) * t / d)
    ph = np.cumsum(contour) / SR
    src = (2 * (ph % 1.0) - 1).astype(np.float32)
    src += breath * white(d, seed)
    y = np.zeros(n, np.float32)
    for f, q, a in formants:
        y += reson(src, f, q) * a
    e = np.sin(np.pi * np.clip(t / d, 0, 1)) ** 0.8
    return (y * e).astype(np.float32)


VOWELS = {"a": ((800, 6, 1.0), (1250, 8, 0.6), (2600, 10, 0.2)),
          "e": ((500, 6, 1.0), (1850, 9, 0.5), (2600, 10, 0.25)),
          "i": ((300, 5, 1.0), (2300, 10, 0.4), (3000, 10, 0.25)),
          "o": ((500, 6, 1.0), (900, 8, 0.6), (2500, 10, 0.15)),
          "u": ((330, 5, 1.0), (800, 7, 0.4), (2400, 10, 0.1))}


def crowd(d=20.0, seed=30, voices=14, f0=(95, 260), rate=(3.0, 6.0), lpf=2600):
    """unintelligible murmur: many voices babbling syllables (no words)."""
    n = N(d)
    out = np.zeros((2, n), np.float32)
    r = rng(seed)
    for v in range(voices):
        base = r.uniform(*f0)
        p = r.uniform(-0.9, 0.9)
        dist = r.uniform(0.3, 1.0)
        tpos = r.uniform(0, 1.0)
        mono = np.zeros(n, np.float32)
        while tpos < d - 0.4:
            if r.random() < 0.18:              # pause between phrases
                tpos += r.uniform(0.4, 1.6)
                continue
            sd = r.uniform(0.09, 0.26)
            vw = VOWELS[r.choice(list(VOWELS))]
            s = voice_syllable(base * r.uniform(0.9, 1.15), sd, vw, seed=int(r.integers(1e9)))
            o = N(tpos)
            mono[o:o + len(s)] += s[:n - o] * r.uniform(0.5, 1.0)
            tpos += sd * r.uniform(0.9, 1.4) + 1 / r.uniform(*rate) * 0.3
        mono = lp(mono, lpf * (0.6 + 0.4 * (1 - dist)))
        out += pan(mono * (1.2 - dist), p)
    out[0] += 0.25 * lp(colored(d, -3, seed + 99), 900) * np.std(out)
    out[1] += 0.25 * lp(colored(d, -3, seed + 98), 900) * np.std(out)
    return simple_reverb(out, 0.6, 0.3)


def kids_laugh(seed=40, n_kids=3):
    """a short burst of children giggling (voiced 'ha-ha-ha', no words)."""
    r = rng(seed)
    d = 2.0
    out = np.zeros((2, N(d)), np.float32)
    for k in range(n_kids):
        f0 = r.uniform(300, 420)
        tpos = r.uniform(0, 0.5)
        p = r.uniform(-0.7, 0.7)
        mono = np.zeros(N(d), np.float32)
        for j in range(int(r.integers(3, 7))):
            sd = r.uniform(0.08, 0.13)
            s = voice_syllable(f0 * (1 - 0.04 * j), sd, VOWELS["a"], seed=int(r.integers(1e9)), breath=0.4)
            o = N(tpos)
            if o + len(s) < len(mono):
                mono[o:o + len(s)] += s * (1 - 0.1 * j)
            tpos += sd + r.uniform(0.05, 0.1)
        out += pan(mono, p)
    return simple_reverb(out, 0.4, 0.2)


def bird_chirp(seed=50, kind=0):
    """tropical bird phrase: FM sweeps / trills."""
    r = rng(seed)
    out = []
    if kind == 0:     # rising whistles
        for j in range(int(r.integers(2, 5))):
            d = r.uniform(0.08, 0.18)
            t = tvec(N(d))
            f = r.uniform(2200, 3200) * (1 + r.uniform(0.2, 0.6) * t / d)
            out.append(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / d) ** 2)
            out.append(np.zeros(N(r.uniform(0.04, 0.12))))
    elif kind == 1:   # fast trill
        d = r.uniform(0.5, 0.9)
        t = tvec(N(d))
        f = r.uniform(3500, 4800) + 600 * np.sin(2 * np.pi * r.uniform(18, 28) * t)
        out.append(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / d) * (0.5 + 0.5 * np.sin(2 * np.pi * 22 * t)))
    else:             # descending 'tee-oo' calls
        for j in range(2):
            d = 0.22
            t = tvec(N(d))
            f = r.uniform(1700, 2400) * (1.3 - 0.5 * t / d)
            out.append(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / d) ** 2)
            out.append(np.zeros(N(0.1)))
    return np.concatenate(out).astype(np.float32)


def parrot(seed=60):
    """harsh parrot squawk."""
    r = rng(seed)
    d = r.uniform(0.25, 0.45)
    t = tvec(N(d))
    fc = r.uniform(1000, 1500) * (1.15 - 0.3 * t / d)
    mod = np.sin(2 * np.pi * fc * 0.5 * t) * 4
    y = np.sin(2 * np.pi * np.cumsum(fc) / SR + mod) + 0.3 * bp(white(d, seed), 1000, 4000)
    y = reson(y.astype(np.float32), 1800, 3) + 0.4 * y
    return (y * np.sin(np.pi * t / d) ** 0.5).astype(np.float32)


def monkey(seed=70):
    """playful monkey hoots 'oo-oo-ah' (voiced, rising)."""
    r = rng(seed)
    parts = []
    for j in range(4):
        d = 0.16 if j < 3 else 0.3
        f0 = 380 + j * 60
        s = voice_syllable(f0, d, VOWELS["u" if j < 3 else "a"], seed=seed + j, breath=0.2)
        parts += [s, np.zeros(N(0.05), np.float32)]
    return np.concatenate(parts)


def frog(seed=80):
    d = 0.5
    t = tvec(N(d))
    pulses = (np.sin(2 * np.pi * 32 * t) > 0.6).astype(np.float32)
    y = reson(pulses, 520, 5) + reson(pulses, 1300, 7) * 0.4
    return (y * np.sin(np.pi * t / d)).astype(np.float32)


def insects(d=20.0, seed=90):
    """cicadas / crickets bed."""
    t = tvec(N(d))
    out = np.zeros((2, N(d)), np.float32)
    r = rng(seed)
    for k in range(4):
        fc = r.uniform(3800, 7500)
        x = bp(white(d, seed + k), fc * 0.9, fc * 1.1)
        rate = r.uniform(18, 45)
        am = (0.5 + 0.5 * np.sin(2 * np.pi * rate * t)) ** 2
        swell = smooth_lfo(d, 0.2, seed + 10 + k, 0.7)
        out += pan(x * am * swell, r.uniform(-0.8, 0.8))
    return out


# ---------------------------------------------------------------- ambience beds (stereo loops)
def amb_wind(d=24.0, seed=100, strength=1.0, whistle=0.0):
    out = []
    for ch in range(2):
        x = colored(d, -5, seed + ch)
        g1 = smooth_lfo(d, 0.25, seed + 10 + ch, 0.85)
        g2 = smooth_lfo(d, 0.7, seed + 20 + ch, 0.5)
        y = lp(x, 500) * g1 + 0.35 * bp(colored(d, -3, seed + 30 + ch), 600, 2500) * g1 * g2
        if whistle > 0:
            y += whistle * 0.12 * bp(white(d, seed + 60 + ch), 850, 1250, 3) * g1 ** 2
        out.append(y * strength)
    return np.vstack(out).astype(np.float32)


def amb_room(d=20.0, seed=110):
    x = lp(colored(d, -3, seed), 300)
    return stereo_wide(x * 0.6, seed)


def amb_rain(d=20.0, seed=120, heavy=0.5):
    r = rng(seed)
    out = np.zeros((2, N(d)), np.float32)
    for ch in range(2):
        out[ch] = bp(colored(d, -1, seed + ch), 500, 9000) * (0.5 + heavy)
        n = N(d)
        drops = np.zeros(n, np.float32)
        k = int(d * (80 + 300 * heavy))
        pos = r.integers(0, n, k)
        drops[pos] = r.uniform(0.2, 1.0, k)
        tt = tvec(N(0.02))
        grain = np.sin(2 * np.pi * 3200 * tt) * np.exp(-tt * 300)
        out[ch] += signal.fftconvolve(drops, grain)[:n] * 0.8
    return out


def amb_waves(d=24.0, seed=130):
    out = []
    t = tvec(N(d))
    for ch in range(2):
        swell = 0.25 + 0.75 * (0.5 + 0.5 * np.sin(2 * np.pi * t / 7.5 + ch * 0.6 + 2 * np.sin(2 * np.pi * t / 23))) ** 2
        x = lp(colored(d, -2, seed + ch), 2500) * swell + 0.3 * hp(white(d, seed + 5 + ch), 3000) * swell ** 3
        out.append(x)
    return np.vstack(out).astype(np.float32)


def amb_birds(d=24.0, seed=140, density=0.6):
    r = rng(seed)
    out = np.zeros((2, N(d)), np.float32)
    tpos = r.uniform(0, 1)
    while tpos < d - 1.5:
        s = bird_chirp(int(r.integers(1e9)), int(r.integers(0, 3)))
        o = N(tpos)
        s = s[:N(d) - o]
        out[:, o:o + len(s)] += pan(s * r.uniform(0.2, 0.7), r.uniform(-0.9, 0.9))
        tpos += r.exponential(1.0 / density)
    return simple_reverb(out, 0.7, 0.35)


def amb_traffic(d=24.0, seed=150):
    """distant city traffic: engine hum, occasional passing cars."""
    r = rng(seed)
    base = np.vstack([lp(colored(d, -4, seed), 400), lp(colored(d, -4, seed + 1), 400)]) * 0.6
    t = tvec(N(d))
    tpos = r.uniform(0, 3)
    while tpos < d - 4:
        cd = r.uniform(2.5, 4.0)
        tt = tvec(N(cd))
        e = np.sin(np.pi * tt / cd) ** 2
        f = r.uniform(70, 110) * (1.06 - 0.12 * tt / cd)
        car = (np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.5 + bp(white(cd, int(r.integers(1e9))), 200, 1500)) * e
        o = N(tpos)
        pdir = r.choice([-1, 1])
        pp = np.linspace(-0.8 * pdir, 0.8 * pdir, len(car))
        out_car = np.vstack([car * np.cos((pp + 1) * np.pi / 4), car * np.sin((pp + 1) * np.pi / 4)])
        base[:, o:o + len(car)] += out_car[:, :base.shape[1] - o] * 0.6
        tpos += r.uniform(2.0, 5.0)
    return base.astype(np.float32)


def amb_rainforest(d=24.0, seed=160, parrots=True):
    out = insects(d, seed) * 0.5 + amb_birds(d, seed + 1, 1.2)
    r = rng(seed + 2)
    if parrots:
        tpos = r.uniform(1, 4)
        while tpos < d - 1:
            s = parrot(int(r.integers(1e9))) * 0.35
            o = N(tpos)
            out[:, o:o + len(s)] += pan(s, r.uniform(-0.8, 0.8))
            tpos += r.uniform(4, 9)
    # distant frogs
    tpos = r.uniform(0, 2)
    while tpos < d - 1:
        s = frog(int(r.integers(1e9))) * 0.2
        o = N(tpos)
        out[:, o:o + len(s)] += pan(s, r.uniform(-0.9, 0.9))
        tpos += r.uniform(1.5, 4)
    out += amb_wind(d, seed + 5, 0.25)
    return out


def amb_playground(d=24.0, seed=170):
    out = crowd(d, seed, voices=12, f0=(240, 380), rate=(4, 7), lpf=3500) * 0.8
    r = rng(seed + 1)
    tpos = r.uniform(0.5, 2)
    while tpos < d - 2.5:
        s = kids_laugh(int(r.integers(1e9)), int(r.integers(2, 4))) * 0.6
        o = N(tpos)
        out[:, o:o + s.shape[1]] += s[:, :out.shape[1] - o]
        tpos += r.uniform(3, 7)
    return out + amb_birds(d, seed + 2, 0.3) * 0.6


AMB = {}


# ---------------------------------------------------------------- part III: the chocolate factory
def amb_factory(d=24.0, seed=180):
    """clean factory hall: low electric hum (50 Hz + harmonics), ventilation air, soft distant machine rhythm."""
    t = tvec(N(d))
    hum = sum(a * np.sin(2 * np.pi * f * t + k) for k, (f, a) in enumerate(((50, 1.0), (100, 0.6), (150, 0.25), (200, 0.12))))
    air = bp(colored(d, -3, seed), 150, 2500) * 0.9
    rhythm = lp(colored(d, -2, seed + 1), 600) * (0.6 + 0.4 * np.clip(np.sin(2 * np.pi * 1.6 * t), 0, 1) ** 4)
    y = 0.18 * hum.astype(np.float32) + air + 0.4 * rhythm
    return simple_reverb(norm_rms(y), 0.8, 0.2, seed)


def sfx_water(seed=320, d=3.0):
    """tap running into a steel basin."""
    y = bp(white(d, seed), 700, 6000) * smooth_lfo(d, 20, seed, 0.5) + 0.4 * lp(colored(d, -2, seed + 1), 900)
    r = rng(seed)
    for _ in range(int(d * 30)):
        o = r.integers(0, N(d) - N(0.04))
        tt = tvec(N(0.04))
        y[o:o + len(tt)] += np.sin(2 * np.pi * r.uniform(900, 2400) * (1 + 3 * tt) * tt) * np.exp(-tt * 120) * 0.4
    return fade(norm_rms(y), 0.15, 0.5)


def sfx_drum(seed=330, d=4.0):
    """rotating roaster drum: low rumble + beans tumbling on each turn."""
    t = tvec(N(d))
    rum = lp(colored(d, -4, seed), 220) * (0.7 + 0.3 * np.sin(2 * np.pi * 0.35 * t))
    tumble = sfx_beans(d, seed + 1)[:len(t)] * (0.5 + 0.5 * np.clip(np.sin(2 * np.pi * 0.35 * t), 0, 1))
    burner = bp(white(d, seed + 2), 400, 2000) * 0.2
    return fade(norm_rms(rum + 0.6 * tumble + burner), 0.4, 0.6)


def sfx_grinder(seed=340, d=4.0):
    t = tvec(N(d))
    f = 32 + 4 * np.sin(2 * np.pi * 0.2 * t)
    ph = np.cumsum(f) / SR
    motor = np.sin(2 * np.pi * ph) + 0.5 * np.sin(4 * np.pi * ph) + 0.3 * np.sin(2 * np.pi * 7.02 * ph)
    grit = bp(colored(d, -2, seed), 300, 3000) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.7 * t))
    return fade(norm_rms(lp(motor.astype(np.float32), 1200) * 0.6 + grit * 0.6), 0.4, 0.6)


def sfx_press(seed=350, d=3.0):
    """hydraulic press: rising pump whine, heavy squeeze, hiss release."""
    t = tvec(N(d))
    f = 120 + 160 * np.clip(t / (d * 0.7), 0, 1)
    pump = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.5
    squeeze = lp(colored(d, -5, seed), 180) * np.clip((t - 0.5) / 1.5, 0, 1)
    hiss = hp(white(d, seed + 1), 3000) * np.clip((t - d * 0.75) / 0.2, 0, 1) * np.exp(-np.clip(t - d * 0.75, 0, None) * 3)
    return fade(norm_rms(lp(pump.astype(np.float32), 1500) + squeeze + 0.5 * hiss), 0.2, 0.3)


def sfx_rollers(seed=360, d=4.0):
    t = tvec(N(d))
    roll = bp(colored(d, -3, seed), 200, 1800) * (0.7 + 0.3 * np.sin(2 * np.pi * 6 * t))
    squeak = np.sin(2 * np.pi * (900 + 40 * np.sin(2 * np.pi * 0.5 * t)) * t) * 0.03
    return fade(norm_rms(roll + squeak.astype(np.float32)), 0.3, 0.5)


def sfx_flow(seed=370, d=3.0):
    """liquid chocolate: thick, slow, glossy pour."""
    y = lp(colored(d, -4, seed), 700) * smooth_lfo(d, 4, seed, 0.5)
    r = rng(seed + 1)
    for _ in range(int(d * 6)):
        o = r.integers(0, N(d) - N(0.12))
        tt = tvec(N(0.12))
        y[o:o + len(tt)] += np.sin(2 * np.pi * r.uniform(150, 380) * (1 + 1.5 * tt) * tt) * np.exp(-tt * 30) * 0.5
    return fade(norm_rms(y), 0.3, 0.5)


def sfx_mixer(seed=380, d=4.0):
    t = tvec(N(d))
    slosh = lp(colored(d, -3, seed), 900) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.8 * t) ** 2)
    motor = np.sin(2 * np.pi * 75 * t) * 0.2 + np.sin(2 * np.pi * 150 * t) * 0.08
    return fade(norm_rms(slosh + motor.astype(np.float32)), 0.4, 0.6)


def sfx_conveyor(seed=390, d=4.0):
    t = tvec(N(d))
    y = lp(colored(d, -3, seed), 400) * 0.6
    for k in range(int(d * 3)):
        o = N(k / 3)
        y[o:o + N(0.15)] += sfx_knock(seed + k, f=260)[:N(0.15)][:len(y) - o] * 0.25
    return fade(norm_rms(y), 0.3, 0.5)


def sfx_cold(seed=400, d=3.0):
    """cooling tunnel: cold air hiss + fan."""
    t = tvec(N(d))
    y = bp(white(d, seed), 1500, 8000) * 0.7 + lp(colored(d, -3, seed + 1), 300) * 0.5 + \
        (np.sin(2 * np.pi * 110 * t) * 0.05).astype(np.float32)
    return fade(norm_rms(y), 0.5, 0.6)


def sfx_taps(seed=410, d=1.6):
    """plastic molds tapped/shaken on the vibrating table."""
    y = np.zeros(N(d), np.float32)
    r = rng(seed)
    for k in range(int(d * 14)):
        o = N(k / 14 + r.uniform(0, 0.01))
        tt = tvec(N(0.05))
        b = (np.sin(2 * np.pi * r.uniform(1400, 2000) * tt) * 0.6 + hp(white(0.05, seed + k), 2500)[:len(tt)]) * np.exp(-tt * 90)
        L = min(len(b), len(y) - o)
        y[o:o + L] += b[:L]
    return fade(norm_rms(y), 0.01, 0.2)


def sfx_wrap(seed=420, d=1.2):
    """wrapping paper folded around a bar."""
    return fade(norm_rms(hp(sfx_rustle(d, seed, 90), 900) + 0.5 * sfx_page(seed + 1, 0.4)[:N(d)].mean() * 0), 0.02, 0.2)


def sfx_box(seed=430):
    """cardboard flaps closing + tape strip."""
    n = N(0.9)
    y = np.zeros(n, np.float32)
    for k, o in enumerate((0.0, 0.18)):
        tt = tvec(N(0.2))
        b = lp(colored(0.2, -2, seed + k), 900) * np.exp(-tt * 25) + np.sin(2 * np.pi * 160 * tt) * np.exp(-tt * 30) * 0.6
        y[N(o):N(o) + len(b)] += b
    tape = sfx_zip(0.4, seed + 5)
    y[N(0.45):N(0.45) + len(tape)] += tape[:n - N(0.45)] * 0.6
    return norm_rms(y)


def amb(name, d):
    """cached 24 s loops for each ambience, tiled to d."""
    if name not in AMB:
        L = 24.0
        gen = {
            "room": lambda: amb_room(L),
            "wind": lambda: amb_wind(L, strength=1.0),
            "wind_soft": lambda: amb_wind(L, seed=104, strength=0.45),
            "wind_storm": lambda: amb_wind(L, seed=106, strength=1.6, whistle=1.0),
            "andes": lambda: amb_wind(L, seed=108, strength=0.8, whistle=1.0) + amb_birds(L, 141, 0.2) * 0.5,
            "rain": lambda: amb_rain(L, heavy=0.6),
            "waves": lambda: amb_waves(L),
            "birds": lambda: amb_birds(L, 142, 0.7) + amb_wind(L, 109, 0.2),
            "market": lambda: crowd(L, 31, voices=16) + amb_birds(L, 143, 0.25) * 0.5,
            "city": lambda: crowd(L, 32, voices=12) * 0.7 + amb_traffic(L) * 0.8,
            "village": lambda: amb_birds(L, 144, 0.8) + crowd(L, 33, voices=4) * 0.4 + insects(L, 91) * 0.2,
            "farm": lambda: amb_birds(L, 145, 0.6) + insects(L, 92) * 0.35 + amb_wind(L, 110, 0.25),
            "playground": lambda: amb_playground(L),
            "rainforest": lambda: amb_rainforest(L),
            "warm": lambda: amb_wind(L, seed=111, strength=0.3) + insects(L, 93) * 0.15,
            "plantation": lambda: amb_birds(L, 146, 0.9) + insects(L, 94) * 0.4 + amb_wind(L, 112, 0.2) +
                                  amb_rainforest(L, 161, parrots=False) * 0.3,
            "rain_leaves": lambda: amb_rain(L, 121, heavy=0.9) + amb_wind(L, 113, 0.5),
            "road": lambda: amb_birds(L, 147, 0.4) + amb_wind(L, 114, 0.4) + amb_traffic(L, 151) * 0.3,
            "port": lambda: amb_waves(L, 131) * 0.8 + amb_traffic(L, 152) * 0.4 + crowd(L, 34, voices=5) * 0.25 +
                            amb_wind(L, 115, 0.4),
            "map": lambda: amb_room(L, 111) + amb_wind(L, 116, 0.2),
            "factory": lambda: amb_factory(L),
            "hygiene": lambda: amb_room(L, 112) * 0.8 + amb_factory(L, 181) * 0.25,
            "square": lambda: crowd(L, 35, voices=10) * 0.6 + amb_birds(L, 148, 0.35) + amb_traffic(L, 153) * 0.2,
        }[name]
        AMB[name] = norm_rms(gen().astype(np.float32), 0.1)
    return loop_to(AMB[name], d, 1.5)


SFX = {
    "rustle": lambda s: sfx_rustle(1.4, s),
    "snap": sfx_snap,
    "page": sfx_page,
    "whoosh": lambda s: sfx_whoosh(0.9, s),
    "whoosh_long": lambda s: sfx_whoosh(2.2, s, 250, 1600, 400),
    "pop": lambda s: sfx_pop(s, 600 + (s % 5) * 90),
    "ding": lambda s: sfx_ding(),
    "chime": sfx_chime,
    "stamp": sfx_stamp,
    "globe": lambda s: sfx_globe_spin(2.6, s),
    "unfold": sfx_unfold,
    "pencil": lambda s: sfx_pencil(1.6, s),
    "tick": sfx_tick,
    "zip": lambda s: sfx_zip(0.6, s),
    "flag": lambda s: sfx_flag(3.5, s),
    "knock": sfx_knock,
    "ball": sfx_ball,
    "rope": sfx_rope,
    "pour": lambda s: sfx_pour(1.6, s),
    "beans": lambda s: sfx_beans(1.0, s),
    "plop": sfx_plop,
    "hummingbird": lambda s: sfx_hum_buzz(1.4, s),
    "creak": lambda s: sfx_creak(1.2, s),
    "parrot": lambda s: parrot(s),
    "monkey": lambda s: monkey(s),
    "frog": lambda s: frog(s),
    "laugh": lambda s: kids_laugh(s),
    "birds": lambda s: bird_chirp(s, 0),
    "chop": sfx_chop,
    "squelch": sfx_squelch,
    "leaves": sfx_leaves,
    "rake": sfx_rake,
    "sack": sfx_sack,
    "truck": sfx_truck,
    "crane": sfx_crane,
    "horn": sfx_horn,
    "thunder": sfx_thunder,
    "hiss": sfx_hiss,
    "bean_pour": sfx_bean_pour,
    "clink": sfx_clink,
    "water": sfx_water,
    "drum": sfx_drum,
    "grinder": sfx_grinder,
    "press": sfx_press,
    "rollers": sfx_rollers,
    "flow": sfx_flow,
    "mixer": sfx_mixer,
    "conveyor": sfx_conveyor,
    "cold": sfx_cold,
    "taps": sfx_taps,
    "wrap": sfx_wrap,
    "box": sfx_box,
}


def sfx(name, seed=1):
    x = SFX[name](seed)
    return norm_rms(x if x.ndim == 1 else x, 0.1)
