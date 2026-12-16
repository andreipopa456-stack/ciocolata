"""Render a part of the film (or stills) with N parallel workers.
usage: render_part.py part1 [--stills t1,t2,...] [--range f0:f1] [--scale 1.0] [--jobs 4]"""
import os, sys, argparse, subprocess, importlib, time
from multiprocessing import Process
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from film.director import render_frame, render_range, Ctx, FPS
from film.gfx import save, ROOT

PARTS = {"part1": ("film.part1", "build"), "part2": ("film.part2", "build"), "part3": ("film.part3", "build"),
         "part4": ("film.part4", "build")}


def get_build(part):
    mod = importlib.import_module(PARTS[part][0])
    return getattr(mod, PARTS[part][1])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("part")
    ap.add_argument("--stills", default=None)
    ap.add_argument("--range", default=None)
    ap.add_argument("--scale", type=float, default=1.0)
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    build = get_build(a.part)
    if a.stills:
        shots = build()
        od = a.out or os.path.join(ROOT, "output", "stills")
        os.makedirs(od, exist_ok=True)
        for tt in a.stills.split(","):
            f = int(round(float(tt) * FPS))
            s = render_frame(shots, f, a.scale)
            nm = [sh.name for sh in shots if sh.start <= f / FPS < sh.end]
            p = os.path.join(od, f"{a.part}_{float(tt):07.2f}.png")
            save(s, p)
            print(p, nm)
        return
    shots = build()
    f0, f1 = int(round(shots[0].start * FPS)), int(round(shots[-1].end * FPS))
    if a.range:
        f0, f1 = [int(x) for x in a.range.split(":")]
    seg_dir = os.path.join(ROOT, "output", "render", a.part)
    os.makedirs(seg_dir, exist_ok=True)
    n = a.jobs
    chunk = (f1 - f0 + n - 1) // n
    procs, segs = [], []
    t0 = time.time()
    for i in range(n):
        s0, s1 = f0 + i * chunk, min(f1, f0 + (i + 1) * chunk)
        if s0 >= s1:
            continue
        out = os.path.join(seg_dir, f"seg_{s0:06d}_{s1:06d}.mp4")
        segs.append(out)
        p = Process(target=render_range, args=(build, s0, s1, out, a.scale))
        p.start(); procs.append(p)
    for p in procs:
        p.join()
    lst = os.path.join(seg_dir, "list.txt")
    open(lst, "w", encoding="utf-8").write("".join(f"file '{s}'\n" for s in segs))
    out = a.out or os.path.join(ROOT, "output", "render", f"{a.part}_video.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", out], check=True)
    print("done", out, f"{(time.time() - t0) / 60:.1f} min", f"frames {f0}-{f1}")


if __name__ == "__main__":
    main()
