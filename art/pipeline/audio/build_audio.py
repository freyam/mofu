"""Our own sounds, synthesised from scratch (no samples): Moss's bark, a double
bark, the pup's yip and a sheep's baa. Short, soft, cute. Off by default in the
plugin; these are only the files.

Out: export/gysa-assets/audio/<name>.wav (+ .ogg, .mp3 through ffmpeg)
Run: uv run python pipeline/audio/build_audio.py
"""
from __future__ import annotations

import json
import shutil
import subprocess
import wave
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "export" / "gysa-assets" / "audio"
SR = 44100


def formant_voice(dur, f0_from, f0_to, formants, jitter=0.0, seed=1):
    """A voiced sound: a gliding pitch, harmonics shaped by vowel formants."""
    rng = np.random.default_rng(seed)
    n = int(SR * dur)
    t = np.arange(n) / SR
    u = t / dur
    f0 = f0_from * (f0_to / f0_from) ** (u ** 0.7)
    f0 = f0 * (1 + jitter * np.sin(2 * np.pi * 31 * t + rng.uniform(0, 6)))
    phase = 2 * np.pi * np.cumsum(f0) / SR
    out = np.zeros(n)
    for h in range(1, 24):
        fh = f0 * h
        amp = np.zeros(n)
        for fc, bw, g in formants:
            amp += g / (1 + ((fh - fc) / bw) ** 2)
        amp *= (fh < SR / 2 - 1000)
        out += amp * np.sin(h * phase) / h ** 0.6
    return out


def envelope(n, attack, decay_tau, hold=0.0):
    t = np.arange(n) / SR
    env = np.minimum(1.0, t / attack)
    env *= np.where(t < attack + hold, 1.0, np.exp(-(t - attack - hold) / decay_tau))
    return env


def noise_burst(n, lo, hi, seed=2):
    rng = np.random.default_rng(seed)
    x = rng.standard_normal(n)
    spec = np.fft.rfft(x)
    f = np.fft.rfftfreq(n, 1 / SR)
    spec *= (f > lo) & (f < hi)
    return np.fft.irfft(spec, n)


def norm(x, peak_db=-6.0):
    x = x - np.mean(x)
    return x / np.max(np.abs(x)) * 10 ** (peak_db / 20)


def fade(x, ms=4):
    k = int(SR * ms / 1000)
    x[:k] *= np.linspace(0, 1, k)
    x[-k:] *= np.linspace(1, 0, k)
    return x


def bark(seed=1, pitch=1.0):
    dur = 0.17
    n = int(SR * dur)
    v = formant_voice(dur, 560 * pitch, 380 * pitch, [(650, 180, 1.0), (1250, 260, 0.55), (2600, 400, 0.18)],
                      jitter=0.012, seed=seed)
    v *= envelope(n, 0.006, 0.05, hold=0.025)
    b = noise_burst(n, 900, 4200, seed + 10) * envelope(n, 0.002, 0.018) * 0.25
    return fade(norm(v + b))


def double_bark():
    gap = np.zeros(int(SR * 0.07))
    return norm(np.concatenate([bark(1), gap, bark(3, 1.06)]))


def yip():
    dur = 0.11
    n = int(SR * dur)
    v = formant_voice(dur, 900, 1150, [(1000, 220, 1.0), (2100, 300, 0.4)], jitter=0.02, seed=5)
    v *= envelope(n, 0.004, 0.035, hold=0.02)
    return fade(norm(v, -8.0))


def baa():
    dur = 0.55
    n = int(SR * dur)
    t = np.arange(n) / SR
    v = formant_voice(dur, 330, 300, [(700, 160, 1.0), (1150, 220, 0.6), (2500, 350, 0.2)], jitter=0.0, seed=7)
    # the sheep bleat: a fast tremolo on a soft "aa"
    v *= 0.6 + 0.4 * np.sin(2 * np.pi * 9.0 * t) ** 2
    v *= envelope(n, 0.03, 0.18, hold=0.2)
    return fade(norm(v, -9.0), 10)


def write_wav(path: Path, x):
    pcm = np.clip(np.round(x * 32767), -32768, 32767).astype("<i2")
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    sounds = {"bark": bark(), "bark-double": double_bark(), "yip": yip(), "baa": baa()}
    meta = {}
    ff = shutil.which("ffmpeg")
    for name, x in sounds.items():
        wav = OUT / f"{name}.wav"
        write_wav(wav, x)
        files = [wav.name]
        if ff:
            for ext, args in (("ogg", ["-c:a", "libvorbis", "-q:a", "4"]), ("mp3", ["-c:a", "libmp3lame", "-q:a", "4"])):
                dst = OUT / f"{name}.{ext}"
                subprocess.run([ff, "-y", "-loglevel", "error", "-i", str(wav), *args, "-map_metadata", "-1",
                                "-fflags", "+bitexact", "-flags:a", "+bitexact", str(dst)], check=True)
                files.append(dst.name)
        meta[name] = {"files": files, "duration_ms": round(1000 * len(x) / SR), "peak_dbfs": round(
            20 * np.log10(np.max(np.abs(x))), 1)}
    (OUT / "audio.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print(json.dumps(meta, indent=1))


if __name__ == "__main__":
    main()
