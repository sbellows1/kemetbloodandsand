# Agent instructions for Kemet: Blood and Sand

This repository is the Board Game Arena (BGA) Studio adaptation of *Kemet: Blood and Sand* (Matagot, 2–5 players). It is a playable, server-validated prototype; `README.md` lists what is implemented and the known prototype boundaries. Production code lives under `modules/`; root config files (`gameinfos.jsonc`, `gameoptions.jsonc`, `gamepreferences.jsonc`, `stats.jsonc`, `dbmodel.sql`, `kemetbloodandsands.css`) and the built images in `img/` are also deployed.

## Architecture and constraints

- Target PHP 8.4 with `declare(strict_types=1);`. Use the `Bga\GameFramework` APIs: `Table`, `States\GameState` with class-return transitions, `StateType`, `#[PossibleAction]`, `UserException`, `$this->bga->notify` and `$this->bga->playerScore`. Verify signatures in `_ide_helper.php` (server) and `bga-framework.d.ts` (client) before using an unfamiliar API.
- All game state is one JSON document in the `kemet_state` table (`dbmodel.sql`), read with `CoreGame::loadState()` and written with `saveState()`, which also updates player scores. Use BGA DB helpers (`DbQuery`, `getUniqueValueFromDB`, `escapeStringForDB`); never open raw `mysqli`/PDO connections.
- The client is the single ES module `modules/js/Game.js`, hand-maintained plain JavaScript (no Dojo `declare`, no `bga-cards`/`bga-animations`). Styles are in `kemetbloodandsands.css`.
- There is no working build. `package.json`/`rollup.config.mjs` point at `src/ts` and `src/scss`, but that template code was moved to `src-disabled/` and is stale. `npm run build` would overwrite `Game.js` and the CSS with the template: do not run it. Adopt TypeScript or a build only as a deliberate, complete migration.
- Never introduce `eval()`, direct `$_GET`/`$_POST`, external CDNs, new network calls or `localStorage`. Keep secrets, SSH keys, SFTP config and personal logs out of Git.
- Randomness that affects play goes through `CoreGame::shuffled()` (Fisher-Yates on `bga_rand()`) or `bga_rand()` directly. Never use raw `shuffle()`, `rand()`, `mt_rand()` or `array_rand()`.
- Prefix every CSS class and DOM id with `kemet-`. Give interactive elements stable, unique ids (needed for tutorials), `cursor: pointer`, visible selection feedback and tap targets of at least 32px. Left-click only, no drag-only interactions, no automatic blocking popups.

## Read before changing code

- Rules: `misc/docs/RULES.md` (summary of the rules as implemented, with what is still unverified). The rulebook PDF is the authority; flag ambiguities instead of inventing rules, and record deliberate departures under "Prototype boundaries" in `README.md`.
- Read `misc/docs/DESIGN.md` before changing the state document, state ids, hidden information, notifications or scoring. `ASSETS.md`, `PROCEDURES.md`, `PLAN.md`, `TODO.md` and `BGA_CHECKLIST.md` in `misc/docs/` cover the other workflows.
- Key files: `modules/php/Game.php` (table class; only extends `CoreGame`), `modules/php/CoreGame.php` (setup, `getAllDatas`, `viewState`, scoring and every rule method), `modules/php/PrototypeRules.php` (component catalogs and the board graph), `modules/php/States/` (one class per state with its actions and `zombie()`). There is no `states.inc.php` or `material.inc.php`.
- `_ide_helper.php` and `bga-framework.d.ts` are framework-provided; refresh them from Studio rather than editing them. `src-disabled/` is reference only and is not deployed.

## State, data and interface rules

- Declare player actions with `#[PossibleAction]` on the state class, validate the acting player and every input server-side, and throw `UserException` for illegal moves. Every active or multiple-active state needs a valid exit and a `zombie()` that makes a legal choice. Use class-return transitions; do not add legacy `possibleactions` arrays or `nextState()` calls.
- Hand a decision to a player with `CoreGame::activate($id)` (extra time plus `changeActivePlayer()`) in the action or game state that then returns the next state. Never change the active player in an active state's `onEnteringState()`: the change never reaches BGA's turn handling, and the game stalls with the wrong player active. `BattleChoice` gives extra time to each chooser it makes multiactive. Keep `getGameProgression()` accurate when changing the scoring or the end condition.
- Hidden information (`diHand`, `battleHand`, uncommitted War Council choices, the facedown War Council discard) reaches only its owner, through `viewState($state, $viewer)` and the private `hand` notification. Any new private data must go through `viewState`. Spectators see all public and no private information.
- Notifications: rule methods queue log events with `CoreGame::event($type, clienttranslate(...), $args)`; `notifyState()` saves, sends them, then a silent public `kemetState` sync and each player's private `hand`. Never generate HTML on the server. Client handlers are `notif_<type>` methods; never trigger `bgaPerformAction` from one.
- `getAllDatas()` plus client `setup()` must rebuild the whole visible state after F5, including pending choices and the viewer's private hands.
- Wrap player-facing PHP strings with `clienttranslate(...)` and client strings with `_('...')`, using placeholders (`${player_name}`) rather than concatenated fragments. Fix untranslated text when you touch it.
- Follow BGA UI/UX: players click highlighted (`.selectable`) components on the board, action boards, market and hand. Confirm/Cancel are status-bar buttons; multi-step choices are local client steps (`this.sel`, `buildStep()`). The play area shows no explanatory text: names and explanations go in tooltips, instructions in the status bar. Use BGA player panels and the game log rather than custom copies. The client mirrors some rules only to decide what to highlight; the server stays authoritative.
- There is no undo or restart. If you add one, follow the BGA undo policy: never change the active player, undo past a random draw, or hide information already revealed.
- Schema changes after release need a migration in `upgradeTableDb()`; until then they need a new Studio table.

## Verify and deploy

From the repository root (Windows host; PHP 8.3 is installed natively through winget, and WSL is not installed):

```powershell
php -l modules/php/CoreGame.php
node --check modules/js/Game.js
```

Lint every modified PHP file. There is no test suite in the repository; for rule logic, a throwaway script outside the repo that stubs `Bga\GameFramework\Table` and `UserException` and calls `CoreGame` methods works well. Report failures honestly; do not claim a run you did not do.

Every change must reach BGA Studio. `tools/deploy-bga.sh` uploads over SFTP, and the project hook in `.claude/settings.json` runs it after every Edit/Write; files changed any other way need `bash tools/deploy-bga.sh <files>` by hand. See `misc/docs/PROCEDURES.md`. Commit only when asked, directly on `main`, and push to `origin main` right after each commit; don't create feature branches.

## Stalled games and debugging

- The user handles browser testing on Studio. Do not drive a browser or play a Studio table unless the user changes that instruction. When authorized: open each player's view of the same test table, reproduce, press F5 in each view, check console/network errors, and confirm every view rebuilds the same state.
- For an HTTP 500 or a stalled transition, use Studio's table and server log pages to find the error reference, state, action and player. There is no verified remote log path or shell; don't invent one. Redact logs before sharing.
- Prefer a fresh table reproduced from a valid setup over forcing a state; the whole game lives in one JSON row, so a hand-edited state can easily break invariants. Save the `kemet_state` row before changing anything.
