"""Acoustic speaker check: does the voice on each script line match the speaker the script names?
Per line: MFCC mean/std + median pitch. (1) unsupervised k-means with 5 clusters vs script labels,
(2) leave-one-out nearest-centroid classification. Writes output/align/speaker_check.txt"""
import json, subprocess, collections
import numpy as np, librosa
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

sr = 16000
pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", "audio/ElevenLabs_Untitled_project.mp3", "-ac", "1", "-ar",
                      str(sr), "-f", "f32le", "-"], capture_output=True, check=True).stdout
y = np.frombuffer(pcm, np.float32)
L = json.load(open("output/align/lines.json", encoding="utf-8"))["lines"]
X, f0s = [], []
for ln in L:
    seg = y[int(ln["start"] * sr): int(ln["end"] * sr)]
    m = librosa.feature.mfcc(y=seg, sr=sr, n_mfcc=20)
    f0 = librosa.yin(seg, fmin=70, fmax=500, sr=sr)
    f0s.append(float(np.median(f0)))
    X.append(np.concatenate([m.mean(1), m.std(1), [np.median(f0) / 10]]))
X = StandardScaler().fit_transform(np.array(X))
labels = [ln["speaker"] for ln in L]
km = KMeans(5, n_init=20, random_state=0).fit(X)
out = []
conf = collections.defaultdict(collections.Counter)
for lab, c in zip(labels, km.labels_):
    conf[c][lab] += 1
out.append("Unsupervised clusters (k=5) vs script speakers:")
agree = 0
for c in sorted(conf):
    top, n = conf[c].most_common(1)[0]
    agree += n
    out.append(f"  cluster {c}: {dict(conf[c])}")
out.append(f"  purity: {agree}/{len(L)} lines = {100 * agree / len(L):.1f}%")
# leave-one-out nearest centroid
spk = sorted(set(labels))
wrong = []
for i in range(len(L)):
    cents = {s: X[[j for j in range(len(L)) if labels[j] == s and j != i]].mean(0) for s in spk}
    pred = min(cents, key=lambda s: np.linalg.norm(X[i] - cents[s]))
    if pred != labels[i]:
        wrong.append((L[i]["id"], L[i]["scene"], labels[i], pred, L[i]["text"][:50]))
out.append(f"Leave-one-out classification: {len(L) - len(wrong)}/{len(L)} lines match the script speaker")
for w in wrong:
    out.append(f"  line {w[0]} (scene {w[1]}): script={w[2]} acoustic={w[3]}  «{w[4]}…»")
out.append("Median pitch per speaker (Hz): " + ", ".join(
    f"{s} {np.median([f for f, l in zip(f0s, labels) if l == s]):.0f}" for s in spk))
open("output/align/speaker_check.txt", "w", encoding="utf-8").write("\n".join(out) + "\n")
print("\n".join(out))
