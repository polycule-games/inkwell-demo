"""Tiny chiptune synth for the demo asset generators (numpy, deterministic, 22.05 kHz mono 16-bit WAV)."""
from __future__ import annotations

import wave

import numpy as np

SR = 22050
RNG = np.random.default_rng(1234)


def midi(n):
    return 440.0 * 2.0 ** ((n - 69) / 12.0)


def _osc(freq, t, shape, duty=0.5):
    ph = (freq * t) % 1.0
    if shape == "sq":
        return np.where(ph < duty, 1.0, -1.0)
    if shape == "tri":
        return 4.0 * np.abs(ph - 0.5) - 1.0
    if shape == "saw":
        return 2.0 * ph - 1.0
    if shape == "sin":
        return np.sin(2 * np.pi * ph)
    if shape == "noise":
        return RNG.uniform(-1, 1, len(t))
    raise ValueError(shape)


def env(n, a=0.005, d=0.05, s=0.6, r=0.05):
    e = np.ones(n, np.float32)
    na, nd, nr = int(a * SR), int(d * SR), int(r * SR)
    na = min(na, n); nd = min(nd, n - na); nr = min(nr, n - na - nd)
    if na: e[:na] = np.linspace(0, 1, na)
    if nd: e[na:na + nd] = np.linspace(1, s, nd)
    e[na + nd:n - nr] = s
    if nr: e[n - nr:] = np.linspace(s, 0, nr)
    return e


def note(freq, dur, shape="sq", vol=0.3, duty=0.5, a=0.004, d=0.05, s=0.6, r=0.04, vib=0.0, slide=0.0):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = freq * (1.0 + slide * t / max(dur, 1e-3)) * (1.0 + vib * 0.01 * np.sin(2 * np.pi * 6 * t))
    if shape == "noise":
        x = _osc(f, t, "noise")
    else:
        # integrate frequency for sweeps
        ph = np.cumsum(f) / SR
        x = _osc(1.0, ph, shape, duty)
    return (x * env(n, a, d, s, r) * vol).astype(np.float32)


def sweep(f0, f1, dur, shape="sq", vol=0.3, duty=0.5, a=0.002, d=0.05, s=0.7, r=0.03):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = f0 + (f1 - f0) * (t / dur)
    ph = np.cumsum(f) / SR
    x = _osc(1.0, ph, shape, duty) if shape != "noise" else RNG.uniform(-1, 1, n)
    return (x * env(n, a, d, s, r) * vol).astype(np.float32)


def noise_hit(dur, vol=0.4, lp=0.5, decay=6.0):
    n = int(dur * SR)
    x = RNG.uniform(-1, 1, n).astype(np.float32)
    # one-pole lowpass: smaller lp = darker
    y = np.zeros(n, np.float32)
    acc = 0.0
    for i in range(n):
        acc += (x[i] - acc) * lp
        y[i] = acc
    return y * np.exp(-decay * np.arange(n) / SR) * vol


def mix(*clips):
    n = max(len(c) for c in clips)
    out = np.zeros(n, np.float32)
    for c in clips:
        out[:len(c)] += c
    return out


def kick(vol=0.5):
    return sweep(150, 45, 0.16, "sin", vol, a=0.001, d=0.12, s=0.0, r=0.02)


def snare(vol=0.3):
    return mix(noise_hit(0.14, vol, 0.7, 24.0), sweep(220, 160, 0.08, "tri", vol * 0.6, a=0.001, d=0.05, s=0.0, r=0.01))


def hat(vol=0.15):
    return noise_hit(0.04, vol, 0.95, 60.0)


def place(buf, clip, t):
    i = int(t * SR)
    if i >= len(buf):
        return
    j = min(len(buf), i + len(clip))
    buf[i:j] += clip[:j - i]


def render_track(bpm, beats, events, tail=0.0):
    """events: list of (beat, clip). Returns float buffer of beats*60/bpm seconds."""
    total = beats * 60.0 / bpm + tail
    buf = np.zeros(int(total * SR) + SR, np.float32)
    for b, clip in events:
        place(buf, clip, b * 60.0 / bpm)
    return buf[:int(total * SR)]


def normalize(x, peak=0.85):
    m = float(np.max(np.abs(x))) or 1.0
    return x * (peak / m)


def write_wav(path, x, peak=0.85):
    x = normalize(x, peak)
    pcm = (np.clip(x, -1, 1) * 32767).astype(np.int16)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


def loop_fade(x, ms=8):
    n = int(ms / 1000 * SR)
    x = x.copy()
    x[:n] *= np.linspace(0, 1, n)
    x[-n:] *= np.linspace(1, 0, n)
    return x
