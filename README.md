# INKWELL

A seven-round word puzzle for the **puzzle kit** in [spritemare](https://github.com/polycule-games/spritemare).
Everything in it is data: JSON tables, a 4,000-word dictionary and generated audio. There is no game code in this repo and no art: the kit draws the tiles.

Letters fall into a well. Trace a path of touching tiles (diagonals count) to spell a word and the tiles burst, the rest drop, and new ones rain in. But the inkwell is
leaking: **ink blots** creep over tiles you can no longer use, and the only way to wash them away is to spell a word right next to them.

| Round | Rule | Goal |
|---|---|---|
| 1 WARM INK | any word | score 250 |
| 2 CHAIN GANG | each word starts with the last letter of the previous one | 6 words in 10 |
| 3 THE LETTER E | every word contains an E | score 500 in 2 minutes |
| 4 BLOT OUT | ink leaks every 8 s | scrub 7 blots |
| 5 NO A ALLOWED | no word may contain A, ink keeps creeping | 7 words in 11 |
| 6 LETTER LADDER | each word longer than the last | a six-letter word in 12 words |
| 7 THE TIDE TURNS | 4+ letters on a 7x7 board, ink floods fast | score 1500 in 3 minutes |

Special tiles: **gold** doubles a word, **bomb** clears the eight tiles around it, **wild** is any letter. Score is letter points x (length - 1), a streak bonus and flat bonuses for long words.
Each round earns up to three stars (clear it, finish with time or words to spare, never cast a bad word). A saved hi-score is kept.

## Play and test

Clone with the engine included (it is the `spritemare/` submodule):

    git clone --recurse-submodules https://github.com/polycule-games/inkwell-demo
    # already cloned without it: git submodule update --init

One-time setup (Python deps for the engine, in a venv the launcher picks up; the desktop preview also needs SDL2, `brew install sdl2`):

    python3 -m venv spritemare/.venv
    spritemare/.venv/bin/pip install -r spritemare/requirements.txt

Then:

    ./spritemare/spritemare run -p .                         # desktop preview (SDL2)
    ./spritemare/spritemare test -p . -t dreamcast -q       # 15 scripted tests, including a full autoplayed run
    ./spritemare/spritemare test -p . -t ps3 -q

Controls (desktop): arrows or WASD move the cursor, **Z** or Space adds the tile under it (press **Z** on the last tile again to cast the word), **X** un-traces a tile,
**C** shuffles the board, **E** shows a hint, Enter pauses. A gamepad works too.

## Edit it

* `tools/make_game.py`: the rounds (rule, goal, limits, ink, board size, tint), letter weights and points, special tiles, tests. Rerun it after editing.
* `tools/wordlist.txt`: the dictionary. `tools/make_assets.py` regenerates the sounds and music (needs numpy, which the engine venv has).

* Game flow: a `rounds` row takes `requires` (a flag; a locked round is skipped) and `on_clear` (a script), and a `specials`
  row takes `flag` (set the first time that tile is used). Here clearing WARM INK runs `scr_warm_ink_clear` (`scripts/story.json`),
  which sets `apprentice`; the finale THE TIDE TURNS `requires` it; the gold tile sets `struck_gold`.

## In the editor

The kit has no maps: the IDE shows a round's board as a grid picture and the tables with typed columns (flag and script
pickers, ranges, colors). The kit's `editor` block (in the engine, `kits/puzzle/kit.json`) tells the Spritemare IDE how to show and edit all of this,
and the engine draws the picture: `spritemare sim -p . --scene scn_play --editor --frames 2 --screenshot out.png` (add
`--editor-handles out.json` to list what can be dragged). See the engine's `docs/EDITOR.md`.

## Which engine this needs

The flags, scripts and editor previews below need a newer engine than the one the `spritemare/` submodule points at
(`21beb6c`). With the pinned engine `validate` passes but the progression tests fail. Until the submodule is bumped, run the
commands from a current engine checkout: `/path/to/spritemare/spritemare test -p /path/to/this/repo -t dreamcast -q`.

See `spritemare/docs/KITS.md` (the `puzzle` section) for the full kit reference.

## Use it inside another game

The kit can also run a round as a script command from any game, of any genre: `puzzle_round ROW` takes over the screen, the calling
script waits, and `result` says how it went (see the engine's docs/KITS.md, "A kit's game as a script command"). Here `scn_cmd` is a
bare scene with none of the kit's props, `scr_dbg_cmd` in `scripts/debug.json` calls the command, and the test
`row_as_script_command` checks that it plays through and hands control back.
