#!/usr/bin/env python3
"""Writes the game data of INKWELL: game.ir.json, tables/, scenes/, scripts/debug.json and tests/tests.json.
The output is plain JSON, so you can edit it by hand afterwards (and never run this again). Needs the engine checkout
for the kit contract and the budget targets:

    spritemare/.venv/bin/python tools/make_assets.py    # sounds and music
    python3 tools/make_game.py                          # data
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ENGINE = ROOT / "spritemare" if (ROOT / "spritemare" / "kits").is_dir() else ROOT.parent / "spritemare"
KIT = json.load(open(ENGINE / "kits" / "puzzle" / "kit.json"))
for d in ("tables", "scenes", "scripts", "tests"):
    (ROOT / d).mkdir(exist_ok=True)


def table(name, rows, columns=None):
    cols = dict(columns if columns is not None else KIT["tables"][name]["columns"])
    (ROOT / "tables" / f"{name}.json").write_text(json.dumps({"name": name, "columns": cols, "rows": rows}, indent=1) + "\n")


# ---------------------------------------------------------------- dictionary
words = [w.strip() for w in open(ROOT / "tools" / "wordlist.txt") if w.strip().isalpha() and 3 <= len(w.strip()) <= 8]
words = sorted(set(w.lower() for w in words))
# long words are worth a flat bonus on top of the length multiplier
table("words", [{"id": w, "bonus": {5: 0, 6: 10, 7: 30, 8: 60}.get(len(w), 0)} for w in words])

# ------------------------------------------------------------------- letters
# weight = how often it is dealt, points = what it scores (Scrabble-ish)
LET = {"a": (9, 1), "b": (2, 3), "c": (3, 3), "d": (4, 2), "e": (12, 1), "f": (2, 4), "g": (3, 2), "h": (2, 4), "i": (8, 1),
       "j": (1, 8), "k": (1, 5), "l": (4, 1), "m": (3, 3), "n": (6, 1), "o": (8, 1), "p": (3, 3), "q": (1, 10), "r": (6, 1),
       "s": (6, 1), "t": (6, 1), "u": (4, 1), "v": (2, 4), "w": (2, 4), "x": (1, 8), "y": (2, 4), "z": (1, 10)}
table("letters", [{"id": k, "weight": v[0], "points": v[1]} for k, v in LET.items()])

table("specials", [
    {"id": "gold", "kind": "gold", "weight": 5, "r": 255, "g": 209, "b": 64},
    {"id": "bomb", "kind": "bomb", "weight": 3, "r": 255, "g": 128, "b": 77},
    {"id": "wild", "kind": "wild", "weight": 3, "r": 199, "g": 158, "b": 250},
])

# -------------------------------------------------------------------- rounds
RC = KIT["tables"]["rounds"]["columns"]


def rnd(id, name, blurb, tint, **kw):
    r = {c: ("" if t == "str" else 0.0 if t == "float" else 0) for c, t in RC.items()}
    r.update({"id": id, "scene": "scn_play", "name": name, "blurb": blurb, "cols": 5, "rows": 5, "min_len": 3, "rule": "free",
              "goal_kind": "score", "shuffles": 3, "hints": 3, "r": tint[0], "g": tint[1], "b": tint[2]})
    r.update(kw)
    return r


ROUNDS = [
    rnd("warm_ink", "WARM INK", "Trace touching tiles to spell words. Longer words score far more. Gold doubles, bombs clear their neighbours, wilds are any letter.",
        (18, 40, 56), goal=250, special_pct=8),
    rnd("chain_gang", "CHAIN GANG", "Every word must begin with the last letter of the word before it. Plan your endings.",
        (38, 30, 62), rule="chain", goal_kind="words", goal=6, limit_words=10, special_pct=10),
    rnd("silent_e", "THE LETTER E", "Every word must contain an E. Easy to say. Race the clock.",
        (56, 34, 40), cols=6, rows=5, rule="contains", rule_arg="e", goal=500, limit_time=120, special_pct=10),
    rnd("blot_out", "BLOT OUT", "The inkwell is leaking! Blots cannot be traced, but any word spelled next to one scrubs it clean.",
        (24, 24, 56), cols=6, rows=6, goal_kind="scrub", goal=7, limit_time=150, blot_every=8.0, blot_count=2, blot_max=40,
        special_pct=10),
    rnd("no_a", "NO A ALLOWED", "A lipogram: no word may contain the letter A. The ink keeps creeping.",
        (50, 36, 24), cols=6, rows=6, rule="avoid", rule_arg="a", goal_kind="words", goal=7, limit_words=11, blot_every=12.0,
        blot_count=1, blot_max=40, special_pct=12),
    rnd("ladder", "LETTER LADDER", "Each word must be longer than the last. Climb to a six-letter word before you run out of words.",
        (22, 52, 44), cols=6, rows=6, rule="ladder", goal_kind="longest", goal=6, limit_words=12, blot_every=12.0, blot_count=1,
        blot_max=40, special_pct=12),
    rnd("tides_turn", "THE TIDE TURNS", "The finale: four-letter words and up while the ink floods in. Scrub it back with big words.",
        (40, 18, 54), cols=7, rows=7, min_len=4, goal=1500, limit_time=180, blot_every=7.0, blot_count=2, blot_max=45,
        special_pct=14, shuffles=4, hints=4),
]
table("rounds", ROUNDS)

SFX = KIT["sfx_slots"]
table("sfx", [{"id": s, "sound": f"sfx_{s}", "volume": 0.5} for s in SFX], {"sound": "asset", "volume": "float"})

# -------------------------------------------------------------------- scenes
def scene(sid, bgm, props, clear):
    (ROOT / "scenes" / f"{sid}.json").write_text(json.dumps({
        "id": sid, "kind": "2d", "bgm_asset": bgm, "clear_rgb": clear,
        "bounds": {"min": [0, 0], "max": [320, 240]}, "props": props, "entities": []}, indent=1) + "\n")


scene("scn_title", "bgm_title", {"puzzle_title": 1}, [0.04, 0.05, 0.16])
scene("scn_play", "bgm_play", {"puzzle_play": 1}, [0.05, 0.08, 0.14])

# ------------------------------------------------------------------- scripts
def dbg(name, **vars):
    return {name: [{"set_var": [k, v]} for k, v in vars.items()]}


scripts = {}
scripts.update(dbg("scr_dbg_play", puzzle_god=1, puzzle_autoplay=12))
for i in range(len(ROUNDS)):
    scripts.update(dbg(f"scr_dbg_r{i + 1}", puzzle_god=1, puzzle_autoplay=12, puzzle_start_round=i))
scripts.update(dbg("scr_dbg_lose", puzzle_start_round=3))
(ROOT / "scripts" / "debug.json").write_text(json.dumps({"scripts": scripts}, indent=1) + "\n")

# ---------------------------------------------------------------------- IR
base = json.load(open(ENGINE / "games" / "starlight_drift" / "game.ir.json")) if (ENGINE / "games" / "starlight_drift" / "game.ir.json").exists() else None
targets = json.load(open(ROOT.parent / "platformer-demo" / "game.ir.json"))["targets"] if base is None else base["targets"]
assets = [{"id": "fnt_main", "kind": "font", "source": "builtin", "size": 10, "antialias": False}]
for s in SFX:
    assets.append({"id": f"sfx_{s}", "kind": "audio_sfx", "source": f"assets_raw/sfx_{s}.wav"})
for n in ("title", "play"):
    assets.append({"id": f"bgm_{n}", "kind": "audio_bgm", "source": f"assets_raw/bgm_{n}.wav", "loop": True, "sample_rate_hz": 22050})
ir = {"ir_version": "1.0.0",
      "game": {"id": "inkwell", "title": "INKWELL", "fixed_hz": 60, "initial_scene": "scn_title", "max_entities_per_scene": 4,
               "kits": ["puzzle"], "default_font": "fnt_main",
               "display": {"virtual_width": 320, "virtual_height": 240, "pixel_perfect": True},
               "input_map": {
                   "move_x": {"type": "axis", "sources": ["left_stick_x", "dpad_lr"]},
                   "move_y": {"type": "axis", "sources": ["left_stick_y", "dpad_ud"]},
                   "shuffle": {"type": "button", "sources": ["face_west"]},
                   "hint": {"type": "button", "sources": ["shoulder_r"]},
                   "confirm": {"type": "button", "sources": ["face_south"]},
                   "cancel": {"type": "button", "sources": ["face_east"]},
                   "menu": {"type": "button", "sources": ["start", "face_north"]}}},
      "state": {"flags": [], "vars": {}}, "targets": targets, "assets": assets, "archetypes": []}
(ROOT / "game.ir.json").write_text(json.dumps(ir, indent=1) + "\n")

# --------------------------------------------------------------------- tests
T = []
T.append({"name": "title_to_round1", "scene": "scn_title", "input": "title_start.input", "frames": 240,
          "expect": {"scene": "scn_play", "vars": {"puzzle_round": 0}, "min": {"vars.puzzle_state": 2}}})
T.append({"name": "trace_and_cast", "scene": "scn_play", "script": "scr_dbg_play", "input": "trace.input", "frames": 600,
          "expect": {"min": {"vars.puzzle_words": 1, "vars.puzzle_score": 10, "vars.puzzle_available": 1}}})
for i, r in enumerate(ROUNDS):
    T.append({"name": f"round{i + 1}_{r['id']}_autoplay", "scene": "scn_play", "script": f"scr_dbg_r{i + 1}", "frames": 4800 if i in (3, 4, 5) else 2400 if i < 6 else 3600,
              "expect": {"min": {"vars.puzzle_total_stars": 1}}})
T.append({"name": "ink_loses_without_words", "scene": "scn_play", "script": "scr_dbg_lose", "input": "idle.input", "frames": 6000,
          "expect": {"vars": {"puzzle_state": 5}, "min": {"vars.puzzle_blots": 1}}})
T.append({"name": "full_run_to_ending", "scene": "scn_play", "script": "scr_dbg_play", "frames": 24000,
          "expect": {"vars": {"puzzle_state": 7}, "min": {"vars.puzzle_total_stars": 7, "vars.puzzle_score": 3000}}})
T.append({"name": "board_renders", "scene": "scn_play", "script": "scr_dbg_play", "frames": 200,
          "visual": {"min_lit_fraction": 0.2}, "expect": {"min": {"vars.puzzle_available": 1}}})
(ROOT / "tests" / "tests.json").write_text(json.dumps({"tests": T}, indent=1) + "\n")
(ROOT / "tests" / "title_start.input").write_text("# title: press start, then start again to skip the round card\n40 tap start\n+90 tap start\n")
(ROOT / "tests" / "trace.input").write_text("# let the intro finish, then trace by hand: confirm adds the tile under the cursor\n"
                                          "100 tap confirm\n+10 tap right\n+10 tap confirm\n+10 tap right\n+10 tap confirm\n+10 tap cancel\n+10 tap action_a\n+10 tap rb\n")
(ROOT / "tests" / "idle.input").write_text("# do nothing: the ink must win\n0 tap start\n+60 tap start\n")
print("words:", len(words), "rounds:", len(ROUNDS), "tests:", len(T))
