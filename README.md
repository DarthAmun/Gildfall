# Guildfall

A trading card game about rival guilds, for 2 to 4 players. This is the online table, with 21 guildmasters and their decks.

**Play:** https://darthamun.github.io/Gildfall/

1. Choose **Play with friends**, pick a guildmaster and press **Open a new room** to get a five-letter code.
2. Send your friends the link of the room, or let them type in the code on the same page.

Players in a room can write to each other with the chat button, in the lobby and during the match. The host can give free seats to computers, so two friends can also play together against two of them.

**Practice** lets you pick any guildmaster and gives you one, two or three opponents on Easy, Medium or Hard. With several, everyone plays for themselves. **Two against two** gives you a partner instead. The computer runs in your browser, follows fixed rules of thumb and only knows what a player in its seat could see. **Play both sides**, on the same page, lets you play both sides.

Every step in a match is shown: cards come to the middle, point at their targets, land, fight and tear. **What they did** above your hand lists what your rivals did since your last turn, and a tap shows a step again. In the **Settings** (start page, or **More** in a match) you choose how the animations run (Normal, Fast, Wait for my tap or Off) turn the sound off and decide if the guildmasters talk.

Guildmasters talk: a short scene opens a match, they say something when a guild gains its first prestige, and your rival has the last word at the end. All lines stand in `SAY` in `index.html`, those of a campaign step in `say` of that step in `CAMPS`.

## The menus

Everything outside a match has one bar with six places (`topbar()`): home, campaigns, matches, worlds, guild and packs. On a phone it sits at the bottom.

- **Home** (`home()`) is a painting of one world. The arrows and signs change the world, and **Enter** opens its campaigns.
- **Campaigns** (`#campaigns`, `#campaigns-lowtide`, `atlas()`) is a map for each world. One campaign opens beside it (`#my-guild/way-<guildmaster>`, `road()`).
- **Worlds** (`#world-lowtide`, `#world-lowtide-cards`, `worldPage()`) is the page of a set over its painting: story, guildmasters, dungeons on a path, guildhalls and cards.
- **Matches** has the weekly challenge, practice (`#practice`), playing with friends (`#friends`) and free matches. Practice and friends both use `setup()` and `picker()`, which list new decks by themselves.

- **Card gallery** (`#gallery`, `gallery()`), **rules** (`#rules/fights`, `rules()`, one chapter at a time), the **deck builder** (`#my-guild/deck-<id>`, `bench()`) and the **room** before a match (`lobby()`) are full-screen paintings too. Long lists of cards turn pages (`leaves()`).

A new set needs an entry in `REALM`: its two paintings, its lines and where its campaigns stand on the map. `card-art/scenes.py` makes the paintings `art/scene-*.webp` out of finished pictures. An address of exactly five letters is always read as a room code, so don't give a page one.

## Guildhalls and the number of dungeons

Every guild has a guildmaster, a guildhall and a deck of 60 cards. There is one dungeon fewer than guilds, and the first guild with 5 prestige wins. Every delve gives 1 prestige (`DELVE`), whichever dungeon it is, so the dungeon cards show no number. The guildhall says how a guild gains more: one way that works again and again, and one goal that counts once per match. Texts and amounts are in `HALLS`, the rules in `bonus()`, `reward()`, `feats()` and `dues()` in `Engine`. The ready decks in `DECKS` name their guildhall in `hall`; `READY` holds more ready decks, with cards of the second set.

`newGame(…,{classic:true})` still plays the rules from before (goal 6, one dungeon for each guild, no guildhalls). Guilds that were saved with 40 card decks are filled up when they load, see `sixty()` in `Guild`.

## Two against two

In Practice, or in a room with four players, two pairs can play against each other. Partners share their prestige and their parties, see each other's hands and can help each other's creatures. Partners sit opposite each other, seats 0 and 2 against 1 and 3. In the code `st.teams` turns it on, and `pal()` in `Engine` says who belongs together: a new card that helps "your creatures" should use it. The rules for players are under **Rules**, Two against two (`#rules/pairs`).

## Tutorial

The tutorial has five lessons, in which Tove explains every step: a first match with one dungeon and a guildhall, fights, card types and loot, keywords and ruses, and Lowtide, the second set. They run on the real rules with a fixed deal, and each lesson sets its own guildhalls and tide. **New here?** on the start page starts the first one, **Tutorial** lists them all. Texts, deals and the rivals' moves are in `Lesson` in `index.html`. The lessons count on the values of the cards they use, so play them again after changing one of them.

**Rules** on the start page and under More in a match explains the whole game. Its address is `#rules`, or `#rules/fights` for one section. The text is in `SECTIONS` in `index.html`; change it together with the rules.

## Your guild

The solo game: try the four starter decks, keep one, win monster cores against the computer, open packs, collect cards and build your own decks. You can bring those decks to a room, too. The guild is saved in the browser, and **Cards**, **Back up your guild** gives you a text to move it to another device.

Whoever beats a rival guild once can face its guildmaster in a **boss battle**. A boss bends the rules and joins your guild when you win. Their texts are in `BOSSES`, what they do is in `BOSS`.

Prices, rewards, pack contents and the rules for building a deck are at the top of `Guild` in `index.html`. **What’s inside** on the Packs page shows the exact chance of every card for the player's collection. `Guild.odds()` works it out, so change it together with `open()` and `special()`.

## Quests, achievements and the weekly challenge

All three are on the **Goals** page of your guild (`#my-guild/goals`). A new quest comes every day, up to three wait, and none runs out. Every Monday brings one strange rule for both sides, worked out from the date, so everyone gets the same one without a server. Big achievements let you choose a card, and one copy of it gets the foil of its set or full art.

Quests are in `QUESTS` and achievements in `AIMS`, both in `Guild`; `count()` adds up a finished match, from what `tally()` in the Engine noted. The strange rules have their texts in `ODD`, what they do is wherever the Engine asks for `st.odd`. Keep all of them independent of the prestige goal, the number of dungeons and the deck size.

## Installing it, and its version

The site can be installed as an app. **Install the game** stands on the start page and in the **Settings**, and from the second visit on the game asks once. Browsers that have no install button get the steps for doing it by hand. An installed game saves all pictures, so playing against the computer works without internet.

**The version goes up by itself with every push to `main`.** It is 1 followed by the number of commits, `.github/build.py` writes it into the page when the site is published, and it shows at the bottom of the start page and in the Settings. Never write a version by hand; `VERSION='dev'` in `index.html` has to stay as it is. The Settings also check for a new version, and the start page says when there is one.

`.github/build.py` decides which files belong to the site (`SITE`), so a new file or folder has to be added there. `python3 .github/build.py <new folder>` builds the site like it is published. What the app does is in `App` in `index.html`, what works without internet is in `sw.js`, name and icons are in `manifest.webmanifest` and `icons/`.

## Working on it

Every large card shows the symbol of its set after its type. Sets are in `SETS`; a card without `set` belongs to the first one, The Gates Stand Open. The second one, Lowtide, is being built card by card: its cards stand in a list of their own below `CARDS` (`set:'lowtide'`), and its tide is `tide()` in `Engine`. The third one, Drowse, has its cards right after them, with its own pack (`WORLD`), amber foil, four campaigns and four bosses. A card whose picture is only a placeholder from the local image model stands in `DRAFT`: the finished picture replaces the files in `art/`, then its id leaves that list.

New cards and decks work with the computer player right away. To teach it how to use them better, see the comment above `Bot` in `index.html`.

The whole game is `index.html`, with its pictures in `art/`. Browsers connect directly to each other through [PeerJS](https://peerjs.com), so there is no server to run.
