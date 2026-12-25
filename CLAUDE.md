# Inkwell

Word-puzzle demo for spritemare's `puzzle` kit. Data only: no C in this repo (the kit draws everything with rectangles and the font).

* Build and test: `./spritemare/spritemare test -p . -t dreamcast -q` (then `-t ps3`). The engine is the `spritemare/` git submodule (`git submodule update --init`); bump it with `git -C spritemare pull origin main` and commit the new pointer.
* Visual tests need `xvfb-run -a -s "-screen 0 1280x1024x24"` on Linux.
* Everything under `tables/`, `scenes/`, `scripts/`, `tests/` and `game.ir.json` is written by `tools/make_game.py`; it overwrites hand edits, so edit either the script or the JSON, not both. Rounds are rows of `RC`/`ROUNDS` in that script.
* `tools/wordlist.txt` is the dictionary source (lowercase, 3..8 letters, one per line); add or remove words there and rerun `make_game.py`.
* Tests use debug vars from `scripts/debug.json`: `puzzle_god` (cannot lose), `puzzle_autoplay` N (the kit's solver casts its best word every N frames), `puzzle_start_round`.
* Test inputs use `confirm` for the south face button; `start` pauses during play but advances cards on the title and between rounds.
* This branch's progression tests and editor previews need a newer engine than the pinned submodule (`21beb6c`): until it is bumped, run a current engine checkout against this folder (`<engine>/spritemare test -p <this repo> -t dreamcast -q`, then `-t ps3`).
* Game flow is data: `rounds.requires` / `on_clear` and `specials.flag` name flags (`game.ir.json` `state.flags`) and scripts (`scripts/story.json`); `make_game.py` writes them.
