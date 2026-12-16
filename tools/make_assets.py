#!/usr/bin/env python3
"""Synthesises Inkwell's sound effects and two music loops (deterministic; overwrites assets_raw/*.wav).
The game has no sprites: the puzzle kit draws tiles and text itself."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sm_synth as sy  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "assets_raw"
OUT.mkdir(exist_ok=True)
m = sy.midi


def seq(notes, shape="sq", vol=0.3, dur=0.07, gap=0.0, **kw):
    clips, t = [], 0.0
    ev = []
    for n in notes:
        ev.append((t, sy.note(m(n), dur, shape, vol, **kw)))
        t += dur + gap
    buf = np.zeros(int((t + 0.3) * sy.SR), np.float32)
    for at, c in ev:
        sy.place(buf, c, at)
    return buf


def make_sfx():
    S = {
        "pick": seq([72], "tri", 0.35, 0.06),
        "back": seq([67], "tri", 0.3, 0.06),
        "word": seq([72, 76, 79], "sq", 0.22, 0.06, duty=0.25),
        "bad": sy.mix(seq([48], "saw", 0.3, 0.14), sy.sweep(220, 110, 0.18, "sq", 0.2)),
        "gold": seq([79, 84, 88, 91], "tri", 0.3, 0.06),
        "bomb": sy.mix(sy.noise_hit(0.35, 0.5, 0.25, 7.0), sy.sweep(180, 40, 0.3, "sq", 0.3)),
        "scrub": sy.mix(sy.noise_hit(0.2, 0.25, 0.7, 12.0), seq([84, 88], "sin", 0.2, 0.07)),
        "blot": sy.mix(sy.sweep(300, 90, 0.2, "sin", 0.4), sy.noise_hit(0.12, 0.2, 0.2, 14.0)),
        "warn": seq([60, 60], "sq", 0.15, 0.05, gap=0.05, duty=0.125),
        "clear": seq([72, 76, 79, 84, 79, 84, 88], "sq", 0.2, 0.09, duty=0.25),
        "fail": seq([67, 63, 60, 55], "saw", 0.22, 0.14),
        "shuffle": sy.mix(sy.noise_hit(0.25, 0.2, 0.5, 8.0), seq([60, 64, 67, 72], "tri", 0.2, 0.05)),
        "hint": seq([84, 88, 84], "sin", 0.25, 0.08),
        "select": seq([76], "sq", 0.2, 0.05, duty=0.25),
        "pause": seq([72, 67], "tri", 0.25, 0.06),
        "star": seq([88, 91, 95], "sin", 0.3, 0.08),
    }
    for k, v in S.items():
        sy.write_wav(OUT / f"sfx_{k}.wav", v, 0.8)


SC = {"min": [0, 2, 3, 5, 7, 8, 10], "dor": [0, 2, 3, 5, 7, 9, 10]}


def bgm(name, bpm, root, scale, prog, seed, bars=8, lead=0.12):
    r = np.random.default_rng(seed)
    sc = SC[scale]
    beat = 60.0 / bpm

    def deg(d, o=0):
        a, i = divmod(d, 7)
        return root + sc[i] + 12 * (a + o)

    ev = []
    for bar in range(bars):
        d0 = prog[bar % len(prog)]
        base = bar * 4
        tri = [deg(d0), deg(d0 + 2), deg(d0 + 4)]
        ev.append((base, sy.note(m(tri[0] - 12), beat * 3.6, "tri", 0.34, s=0.8, r=0.1)))
        for i in range(8):
            ev.append((base + i * 0.5 + 0.25, sy.note(m(tri[[0, 1, 2, 1][i % 4]] + 12), beat * 0.3, "sin", 0.1, s=0.5, r=0.06)))
        pos, d = 0.0, d0 + 4
        while pos < 4.0:
            dur = float(r.choice([1.0, 1.0, 1.5, 0.5, 2.0]))
            if r.random() < 0.3:
                pos += dur
                continue
            d = int(np.clip(d + int(r.integers(-2, 3)), d0 + 1, d0 + 8))
            ev.append((base + pos, sy.note(m(deg(d, 1)), min(dur, 4.0 - pos) * beat * 0.9, "tri", lead, s=0.6, vib=0.4, r=0.1)))
            pos += dur
        ev.append((base, sy.kick(0.22)))
        ev.append((base + 2, sy.snare(0.1)))
        for h in range(4):
            ev.append((base + h + 0.5, sy.hat(0.05)))
    buf = sy.render_track(bpm, bars * 4, ev)
    sy.write_wav(OUT / f"{name}.wav", sy.loop_fade(buf), 0.8)


if __name__ == "__main__":
    make_sfx()
    bgm("bgm_title", 84, 57, "dor", [0, 5, 3, 4], 11)
    bgm("bgm_play", 96, 55, "min", [0, 3, 5, 4], 12, lead=0.1)
    print("wrote", len(list(OUT.glob("*.wav"))), "wavs")
