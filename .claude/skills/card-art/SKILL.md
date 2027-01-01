---
name: card-art
description: Make, check, approve and add pictures for Guildfall cards with Amon's local image model (FLUX 3 Image Klein in ComfyUI). Use for any request about card art, card pictures, art descriptions or the art style.
---
# Card art for Guildfall

Pictures can only be made on Amon's computer, where ComfyUI is in `~/ComfyUI`. In any other session, write descriptions into `card-art/cards.json` and stop there.

## Rules from Amon
- Fantasy only. No science fiction, steampunk or religious themes (write "ruined hall", not "temple").
- No text, borders or card frames in the picture. The game draws those.
- Descriptions say what is shown. Style stands only in `card-art/styles/`.
- The prompt upsampler stays off, because it rewrites the style.
- Never imitate named artists, existing games or their characters.
- Amon chooses the style. His pick becomes the one fixed reference (`reference` in `card-art/setup.json`): always that same file, never a newly made picture.
- No full card list before Amon approved the small set.
- Never overwrite or delete approved art. `make_art.py approve` runs only after Amon said yes to that picture.

## Steps
1. `curl -s http://127.0.0.1:8188/system_stats` shows if ComfyUI runs. If not: `cd ~/ComfyUI && .venv/bin/python main.py`, in the background.
2. Find the card's entry in `card-art/cards.json`, by its id in `CARDS` or `DUNGEONS` of `index.html`. If there is none, write one from name, type, race, home world and rules text: one clear subject, a setting, a mood, accent colours.
3. `python3 card-art/make_art.py show <id>` prints the prompt, `make <id>` makes the picture (about 40 seconds). Run one `make` at a time: it writes to `cards.json`.
4. Open the picture yourself, at full size and at 320x200. Check anatomy, stray text, one clear subject at card size, and that it fits the other cards. Write what you saw into `verdict` of that try.
5. Wrong? Change the description, not only the seed, and try again, three times at most. Then show Amon the best one and say what is still wrong.
6. After Amon's yes: `approve <id> <try>`, then `export <id> --focus "50% 40%"`, look at the close-up, and add the id to `PICS` and `TALL` in `index.html`.
7. Put a copy of the approved original into the project library, next to the others in `card-art/originals/`.

Sizes: cards 1536x1152 (4:3), dungeons and guildhalls 1792x1008 (16:9). In the game: 960x720 or 960x540, and a 320x200 close-up for cards. The big originals are for printing.
