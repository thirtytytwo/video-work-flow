"""Render original narration per breath group and measure actual speech edges."""
import asyncio
import json
import subprocess
import sys
from pathlib import Path

import edge_tts
import imageio_ffmpeg
import numpy as np
from scipy.io import wavfile

root = Path(__file__).resolve().parent
lines = json.loads((root / (sys.argv[2] if len(sys.argv)>2 else "台词.json")).read_text("utf-8"))
rate = sys.argv[1] if len(sys.argv) > 1 else "+0%"
destination = root / "配音" / (sys.argv[3] if len(sys.argv)>3 else ("v" + rate.replace("%", "")))
destination.mkdir(parents=True, exist_ok=True)

async def synthesize(index, text):
    stem = destination / f"{index:02}"
    mp3 = stem.with_suffix(".mp3")
    if not mp3.exists() or mp3.stat().st_size == 0:
        await edge_tts.Communicate(text, "zh-CN-XiaoxiaoNeural", rate=rate).save(str(mp3))
    data = subprocess.check_output([imageio_ffmpeg.get_ffmpeg_exe(), "-loglevel", "error", "-i", str(mp3), "-ac", "1", "-ar", "48000", "-f", "s16le", "-"])
    samples = np.frombuffer(data, "<i2")
    windows = samples[:len(samples)//240*240].astype(float).reshape(-1, 240)
    voiced = np.flatnonzero(np.sqrt(np.mean(windows**2, axis=1)) > 68)
    start = max(0, (voiced[0]-6)*240)
    end = min(len(samples), (voiced[-1]+13)*240)
    edited = samples[start:end].copy()
    ramp = np.linspace(0,1,120)
    edited[:120] = edited[:120]*ramp
    edited[-120:] = edited[-120:]*ramp[::-1]
    wavfile.write(stem.with_suffix(".wav"),48000,edited)
    return round(len(edited)/48000,3)

async def main():
    durations=[]
    for i, (_,line) in enumerate(lines):
        durations.append(await synthesize(i,line))
    (destination/"durations.json").write_text(json.dumps(durations), "utf-8")
    print(rate, durations, sum(durations))

if __name__ == "__main__":
    asyncio.run(main())
