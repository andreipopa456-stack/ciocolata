"""Step 1: Whisper transcription with word timestamps (faster-whisper, large-v3, CPU int8)."""
import json, sys, time, subprocess
import numpy as np
from faster_whisper import WhisperModel

audio, out = sys.argv[1], sys.argv[2]
model = WhisperModel("large-v3", device="cpu", compute_type="int8", cpu_threads=4)
prompt = ("Andrei, Kofi, Sofia, bunicul Pedro, doamna Marie. Ghana, Accra, Ecuador, Quito, "
          "Chimborazo, Akwaaba, Tetteh Quarshie, Theobroma cacao, Belgia, Bruxelles.")
t0 = time.time()
pcm = subprocess.run(["ffmpeg","-v","error","-i",audio,"-ac","1","-ar","16000","-f","f32le","-"],capture_output=True,check=True).stdout
samples = np.frombuffer(pcm, np.float32)
segs, info = model.transcribe(samples, language="ro", word_timestamps=True, beam_size=5,
                              initial_prompt=prompt, vad_filter=False,
                              condition_on_previous_text=False)
res = []
for s in segs:
    res.append({"start": s.start, "end": s.end, "text": s.text,
                "words": [{"w": w.word, "s": w.start, "e": w.end, "p": w.probability} for w in s.words]})
    print(f"[{s.start:7.2f}-{s.end:7.2f}] {s.text}", flush=True)
json.dump({"duration": info.duration, "segments": res}, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("done in", time.time() - t0)
