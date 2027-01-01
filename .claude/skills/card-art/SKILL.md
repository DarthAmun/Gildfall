---
name: card-art
description: Make drafts and placeholder pictures for Guildfall cards with Amon's local image model (FLUX 3 Image Klein in ComfyUI). Use for prototypes of important characters, placeholder art for a new set, and for any question about local card pictures.
---
# Local card pictures for Guildfall

The local model is for **prototypes** of important characters and **placeholders** for a new set. The finished pictures are made by Amon in Nano Banana, from written prompts. Never present a local picture as the finished one.

Pictures can only be made on Amon's computer, where ComfyUI is in `~/ComfyUI`. In any other session, write descriptions into `card-art/cards.json` and stop there.

## Heat
Amon's laptop gets very hot. After 10 pictures `make_art.py` waits 5 minutes and until the graphics card is at 50 degrees or less. It counts across runs, and it also stops at 85 degrees. Never shorten this, never work around it by calling ComfyUI directly, and make only the pictures that are needed. Run longer jobs in the background.

## Rules from Amon
- Fantasy only. No science fiction, steampunk or religious themes (write "ruined hall", not "temple").
- No text, borders or card frames in the picture. The game draws those.
- Descriptions say what is shown. Style stands only in `card-art/styles/`. The style is `painted` (Painted epic), as text only.
- No style reference picture by default. Old pictures pull in their own set: Farlight brings the night sea of Lowtide, which is wrong for Drowse. Several references copy even more objects. `--ref` is only for a test Amon asks for.
- The prompt upsampler stays off, because it rewrites the style.
- Never imitate named artists, existing games or their characters.
- Never overwrite or delete a finished or approved picture. The script refuses to. `approve` and `--replace` only after Amon said yes to that picture.

## Steps
1. `curl -s http://127.0.0.1:8188/system_stats` shows if ComfyUI runs. If not: `cd ~/ComfyUI && .venv/bin/python main.py`, in the background.
2. Find the card in `card-art/cards.json`, by its id in `CARDS` or `DUNGEONS` of `index.html`. If it is missing, write an entry from name, type, race, home world and rules text: one clear subject, a setting, a mood, accent colours. A new set needs one line about its world in `setup.json`.
3. `python3 card-art/make_art.py show <id>` prints the prompt, `make <id>` makes the picture (about 15 seconds). One `make` at a time: it writes to `cards.json`.
4. Open the picture yourself, at full size and at 320x200. Check anatomy, stray text and one clear subject. Write what you saw into `verdict` of that try. If it is wrong, change the description, not only the seed, three tries at most.
5. Prototype: show it to Amon. What works goes into the prompt for Nano Banana.
6. Placeholder: `placeholder <id> <try> --focus "50% 40%"`, then add the id to `PICS` and `TALL` in `index.html`. Say in the pull request which cards are placeholders.
7. When the finished picture comes, it replaces the files in `art/`. Remove `placeholder` from the card in `cards.json`, so the script protects it from then on.

What the model often gets wrong: peoples that don't exist (the Reefkin became humans or axolotls), "sea roses" became garden roses, small crowds became armies. Describe such things plainly.

Sizes: cards 1536x1152 (4:3), dungeons and guildhalls 1792x1008 (16:9). In the game: 960x720 or 960x540, and a 320x200 close-up for cards.
