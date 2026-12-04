# Kemet: Blood and Sand implementation

This is a Board Game Arena adaptation. The server is `modules/php/Game.php` (which only loads `PrototypeRules.php` and `CoreGame.php` and extends `CoreGame`) and the state classes in `modules/php/States/`; BGA instantiates the game and routes actions to the current state. `modules/js/Game.js` is the ES module client, and `kemetbloodandsands.css` styles it. The client sends actions through BGA, receives state arguments and notifications, and renders the board, action boards, market and hands. Server validation is authoritative. Options, preferences and statistics are defined by the root JSONC files.

`CoreGame.php` holds every rule: setup and the starter tile choice (`chooseStarter`), turn tokens (`requireSlot`, `useSlot`, `slotAllowed`, `afterAction`, `endTurn`), actions (`doPray`, `doRaise`, `doBuy`/`acquireTile`, `doRecruit`, `doMove`, `playDayCard`), creatures (`placeCreature`, `syncCreatures`), battle (`battleIfNeeded`, `battleChoice`, `confront`, `woundChoice`, `resolveBattle`, `retreatOptions`, `battleAftermath`), night (`resolveNight`, `nightPower`), Destiny (`startDestiny`, `chooseDestiny`), scoring (`score`, `controller`) and PP accounting (`cost`, `spend`, `gain`, `tileBonus`). `PrototypeRules.php` holds the static data: the action spaces (`SLOTS`), battle and DI card catalogs, the 64 Power tiles (`tiles()`, filtered by `tilesInPlay()`), the city sites and shared zones, player-count layouts and the land links of the board graph.

## Persistence

The custom schema in `dbmodel.sql` is one table; BGA supplies its framework tables (`player`, `global`, `stats`, `gamelog`).

| Table | Purpose | Key fields |
| --- | --- | --- |
| `kemet_state` | The whole game state as one JSON document, row `id = 1` | `id`, `state_json` (LONGTEXT) |

`loadState()` decodes it and `saveState()` writes it back with `REPLACE INTO` and sets every `player_score` from `score()`. Top-level keys of the document:

| Key | Contents |
| --- | --- |
| `round`, `order`, `turnIndex` | Current Day, turn order (player ids as strings), turn counter within the Day (5 turns per player) |
| `colors` | The Power tile colors in play this game (2, 3 or 4 of ruby, sapphire, diamond, onyx) |
| `zones` | Board graph: kind (`district`, `temple`, `sanctuary`, `desert`), city owner, `units` per player, `pyramid` (owner, color, level), `neighbors`, `obelisk`, `harbor`, prayer value, map position |
| `players` | Per player: `pp`, `permanent` FP, `veterans`, `extraUnits` (Mercenaries), action `slots`, `silverSlots`, `goldUsed`, colors `bought` this round, `tiles`, `creatures` (tile → zone or null), battle deck/hand/discard/played, `diHand` |
| `market` | Power tile key → still available |
| `diDeck`, `diDiscard` | DI draw and discard piles (never sent to clients) |
| `turn` | The current turn: colored/silver/gold token played, pending choice |
| `battle` | Current battle or null: zone, attacker, defender, committed `choices`, `step`, spy, wound queue, totals, winner, loser |
| `starter`, `night`, `nightPowers`, `destiny` | Queues and choices of the setup tile choice, Night, Night Powers and Destiny phases, or null |

Hex or grid coordinates are not used: zones are named nodes and moves are paths of zone keys. Map positions are percentages of the printed board image (`W = 1381, H = 1700` in `Game.js`). Changing the shape of the document on a live table needs a migration in `upgradeTableDb()`; until release, start a new table.

## Hidden information

`viewState($state, $viewer)` builds every client copy. It removes `diDeck` and `diDiscard`, replaces each player's hands with counts, adds back the viewer's own `diHand` and `battleHand`, masks War Council choices while the `cards` step is open (except a Spy owner's view of the committed opposing card), and strips the facedown discard after reveal. `getAllDatas()` returns `viewState` for the current player plus the static catalogs from `definitions()`.

## State flow

| ID | State | Type | Purpose |
|----|-------|------|---------|
| 5 | `StarterTile` | active, reverse turn order | setup choice of a Level 1 Power tile |
| 10 | `PlayerTurn` | active | colored token, optional silver/gold tokens, creatures, day DI cards; checks the 9-FP win at turn start |
| 20 | `BattleChoice` | multiple active (attacker and defender) | secret War Council choice; with Spy the opponent chooses first |
| 25 | `BattleWound` | active | Divine Wound discards, attacker then defender |
| 30 | `BattleAftermath` | active | steps `loser` → `retreat` (winner picks zone) → `winner` |
| 40 | `NightChoice` | active, in turn order | offerings and veteran spending; then `resolveNight` |
| 45 | `NightPowers` | active | Vision discards, then Hand of God |
| 50 | `Destiny` | active | turn-order choice, fewest FP first |
| 90 | `NextPlayer` | game | advances the turn; after 5 actions each, starts Night |
| 98 | `EndScore` | game | sets `player_score_aux` for the tie-breaker and ends the game (99) |

Every transition into an active state first calls `CoreGame::activate()` on the player who decides next (setup uses `changeActivePlayer()` directly); `PlayerTurn` re-entries during a turn go through `afterAction()`. `setupNewGame` returns `StarterTile`. A Day is `PlayerTurn` → `NextPlayer` repeated, branching into `BattleChoice` → (`BattleWound`) → `BattleAftermath` → back to `PlayerTurn` (via `afterAction`) whenever an action ends in an occupied zone. After `5 × players` turns, `NextPlayer` enters `NightChoice` → (`NightPowers`) → `Destiny` → `PlayerTurn` of the next Day. `PlayerTurn::onEnteringState` ends the game into `EndScore` when the active player starts a turn with at least 9 FP and no one has more.

## Notifications

Rule methods queue `[type, message, args]` with `event()`; `player_id`/`player_id2` add `player_name`/`player_name2`, and zones go in as `zoneArg()` nested log args. `notifyState()` runs `syncCreatures`, saves, sends the queued events to everyone (the client animates `move`, `battleStart`, `recruit`, `raise`, `buy`, `recall`, `battleResolved`), then one silent public `kemetState` with the public `viewState`, then a private `hand` to each player. Every sync sends the full public state, so keep the document small (see `BGA_CHECKLIST.md`).

## Scoring

`score()` = permanent FP (Battle and Divine FP) + 1 per controlled Temple + 1 per controlled Level 4 Pyramid. A zone is controlled by the only player with units in it, or, for an empty District, by its city owner. `getGameProgression()` is the best score as a percentage of 9, capped at 99.

## Testing

There is no automated suite. Lint with `php -l` and `node --check` and exercise rule methods from a throwaway script that stubs the framework (see `PROCEDURES.md`). Neither reproduces the live BGA state engine, MySQL or the browser; those need a Studio table.
