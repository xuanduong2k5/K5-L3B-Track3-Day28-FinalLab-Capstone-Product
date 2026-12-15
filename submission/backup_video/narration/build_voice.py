"""Tổng hợp lời đọc (macOS `say -v Linh`, miễn phí, chạy máy) theo từng câu và ghi mốc thời gian.

Chạy: python3 narration/build_voice.py  → assets/voice/<scene>.wav và narration/timings.json
"""
import json, re, subprocess, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "assets" / "voice"
GAP = 0.25          # nghỉ giữa hai câu (giây)
SCENES = ["hook", "chain", "paid", "poison", "numbers", "close"]


def dur(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                          "-of", "csv=p=0", str(p)]).strip())


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    timings = {}
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        silence = tmp / "gap.wav"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono",
                        "-t", str(GAP), str(silence)], check=True)
        for scene in SCENES:
            text = (HERE / f"{scene}.txt").read_text(encoding="utf-8").strip()
            sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if s.strip()]
            parts, t, marks = [], 0.0, []
            for i, s in enumerate(sentences):
                aiff, wav = tmp / f"{scene}{i}.aiff", tmp / f"{scene}{i}.wav"
                subprocess.run(["say", "-v", "Linh", "-r", "175", "-o", str(aiff), s], check=True)
                subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(aiff), "-ar", "44100", "-ac", "1", str(wav)],
                               check=True)
                d = dur(wav)
                marks.append({"text": s, "start": round(t, 3), "end": round(t + d, 3)})
                parts += [wav, silence]
                t += d + GAP
            lst = tmp / f"{scene}.txt"
            lst.write_text("".join(f"file '{p}'\n" for p in parts[:-1]))
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst),
                            "-ar", "44100", "-ac", "1", str(OUT / f"{scene}.wav")], check=True)
            timings[scene] = {"duration": round(dur(OUT / f"{scene}.wav"), 3), "sentences": marks}
    (HERE / "timings.json").write_text(json.dumps(timings, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for k, v in timings.items():
        print(k, v["duration"], [(m["start"], m["end"]) for m in v["sentences"]])


if __name__ == "__main__":
    main()
