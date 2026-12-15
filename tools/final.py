"""Assemble the final deliverables from the rendered parts.

needs: output/render/part{1..4}_video.mp4 and `build_audio.py full`
       (output/audio_{voice,effects,music}.wav + output/render/full_audio_mix.wav)
writes: output/film_final.mp4       picture + full mix (voice + effects + music)
        output/film_voice_only.mp4  picture + voice only
"""
import os, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = os.path.join(ROOT, "output", "render")
O = os.path.join(ROOT, "output")


def run(*a):
    subprocess.run(["ffmpeg", "-y", "-v", "error", *a], check=True)


def main():
    lst = os.path.join(R, "final_concat.txt")
    with open(lst, "w", encoding="utf-8") as f:
        for i in range(1, 5):
            f.write(f"file '{os.path.join(R, f'part{i}_video.mp4')}'\n")
    video = os.path.join(R, "film_video.mp4")
    run("-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", "-movflags", "+faststart", video)
    for out, audio in (("film_final.mp4", os.path.join(R, "full_audio_mix.wav")),
                       ("film_voice_only.mp4", os.path.join(O, "audio_voice.wav"))):
        run("-i", video, "-i", audio, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k",
            "-ar", "48000", "-shortest", "-movflags", "+faststart", "-metadata", "title=Călătorie în lumea ciocolatei",
            "-metadata:s:a:0", "language=ron", os.path.join(O, out))
        print("wrote", out)


if __name__ == "__main__":
    main()
