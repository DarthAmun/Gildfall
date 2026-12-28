# Guildfall

A trading card game about rival guilds, for 2 to 4 players. This is the online table, with three starter decks.

**Play:** https://darthamun.github.io/Gildfall/

1. Pick a deck and press **Open a new room** to get a five-letter code.
2. Your friends open the same link, type in the code and join.

**Play the computer** gives you an opponent on Easy, Medium or Hard. It runs in your browser, follows fixed rules of thumb and only knows what a player in its seat could see. **Practice alone**, in the same menu, lets you play both sides.

New cards and decks work with the computer player right away. To teach it how to use them better, see the comment above `Bot` in `index.html`.

The whole game is `index.html`, with its pictures in `art/`. Browsers connect directly to each other through [PeerJS](https://peerjs.com), so there is no server to run.
