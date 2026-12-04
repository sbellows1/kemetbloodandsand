# Assets and rendering

Artwork is under `img/`. The publisher's print PDFs also sit in `img/` locally but are gitignored and never deployed; `tools/build-art.py` turns them into the deployed sprites. `kemetbloodandsands.css` and `modules/js/Game.js` are the rendering sources. `tools/deploy-bga.sh` deploys every `img/*.jpg` and `img/*.png`, so keep reference or preview images out of `img/`. `prototype-hero.jpg`, `prototype-poster.jpg` and `prototype-power-art.jpg` are not referenced by the client or CSS but are still deployed (see `TODO.md`).

## Sprites

| File | Contents | Used by |
| --- | --- | --- |
| `prototype-board.jpg` | Game board front, white print edges cropped; the interactive map | `#kemet-map` background, 1381 × 1700 coordinate frame |
| `prototype-players.jpg` | Five divinity portraits in one row | player panel portraits (`.kemet-portrait`), indexed by `PORTRAITS` |
| `player-boards.jpg` | 5 Individual boards, 720 × 516 each, stacked in player-color order red, orange, blue, green, black | action boards; `PORTRAITS` maps player color to index |
| `power-tiles.jpg` | All 64 Power tiles, 8 × 8 grid of 195 × 172, punchboard order | market, player panels, tooltips; each tile's `art` index in `PrototypeRules::tiles()` |
| `di-cards.jpg` | Five printed DI card faces from the Player Aid, one row | hand and tooltips; `DI_ART` in `Game.js` |
| `acquire-tokens.png` | Four Acquire emblems with transparent token fields | Buy spaces; `BUY_SPACES` in `Game.js` |
| `silver-token.png` | Silver Action token cropped from the rulebook | silver token; gold token reuses it with a gold tint |
| `battle-sample.jpg` | Battle card illustration from the rulebook | shared art for every Battle card, values overlaid |

Rebuild with `py -3 tools/build-art.py` from the repo root (needs Pillow and PyMuPDF), then deploy the changed images by hand (`bash tools/deploy-bga.sh img/<file>`): the Edit/Write hook does not see generated files. Keep each image under 1 MB.

## Board positions

Zone markers are placed from the `x`/`y` values in `PrototypeRules::citySiteDefs()` and `commonZones()`, in pixels of the 1381 × 1700 board frame. Action spaces on the Individual board art are `BOARD_SPACES`, `BUY_SPACES` and `GOLD_SPACE` in `Game.js`, in percentages of the board image. If a sprite is rebuilt at a different size or crop, update these together and check every space in Studio.

## Missing artwork

The supplied PDFs have no standalone faces for the eight Battle cards, no full DI card sheet, no colored or gold Action token faces, no troop, creature or pyramid model art, and no Wrryt Storm / Shetyw Barrier Special Battle cards. Current stand-ins: Battle cards share `battle-sample.jpg`; the Reinforcement DI card is a CSS placeholder (it must not look like the printed Tactical Support card); colored tokens are plain discs; the two Special Battle cards show their Power tile art and are flagged as provisional in their tooltips. Do not invent card faces; ask for the source files.

## CSS and accessibility

All classes and ids use the `kemet-` prefix (BGA's namespace requirement). Interactive pieces are `<button>` elements with `aria-label`s, keyboard focus outlines, static highlights and touch targets of at least 32px. Game preference 100 toggles color symbols (`kemet-symbols-on` / `kemet-symbols-off`, on by default; `SYMBOLS` in `Game.js`) so pieces are not distinguished by hue alone. `README.md` says the client respects reduced-motion settings, but neither `Game.js` nor the CSS checks `prefers-reduced-motion` today; add that check if you add or touch animations. The game inherits BGA's font; there is no custom font or audio pipeline. After visual changes, check desktop and mobile widths, zoom, dark mode and the spectator view in Studio.
