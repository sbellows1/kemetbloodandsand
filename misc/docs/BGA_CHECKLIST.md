# BGA standards checklist

This file tracks Kemet: Blood and Sand against BGA Studio's pre-release requirements. Status reflects what the repository shows on 2026-12-03. A tick means the item is present in the code; "verified" is stated only where it was tested.

## Backend

- [x] `getGameProgression()` is implemented in `CoreGame.php` (best FP as a share of 9). `NextPlayer` sets `updateGameProgression`.
- [x] **Extra time.** Every hand-off to a player goes through `CoreGame::activate()` (extra time plus active player), and `BattleChoice` gives extra time to each chooser. Verified on Studio table #1012484 on 2026-12-03: clocks rose at the start of Day 1, at each Day turn, War Council, both aftermath hand-offs, Night and Destiny. `BattleWound` and `NightPowers` hand-offs were not exercised.
- [x] `zombie()` exists on every player-facing state: `StarterTile`, `PlayerTurn`, `BattleChoice`, `BattleWound`, `BattleAftermath`, `NightChoice`, `NightPowers`, `Destiny`. Live zombie behavior is unverified.
- [x] **Randomness.** Turn order, the Power tile colors, the DI deck and the DI reshuffle in `drawDi()` use `CoreGame::shuffled()`, a Fisher-Yates shuffle on `bga_rand()` (distribution checked locally with a stub). Do not add raw `shuffle()`, `rand()`, `mt_rand()` or `array_rand()`.
- [x] **Tie-breaker.** `tie_breaker_description` is set in `gameinfos.jsonc`, and `EndScore` sets `player_score_aux` to 1 for the winner. Check that a tie at 9+ FP ranks as described.
- [x] **Undo policy.** There is no undo or restart, so nothing can roll back a draw or change the active player. Revisit if one is added.
- [ ] **DB size.** The state is one JSON row (`REPLACE INTO`), so it does not grow over the game, but every `notifyState()` sends the full public state in `kemetState`, and logs count toward the 64MB per-table limit. Measure a full game's log size, or send smaller deltas.
- [ ] **Post-release migrations.** `upgradeTableDb()` is empty. After publication, changes to the schema or to the shape of the state document need a migration there.
- [ ] **Translations.** Some player-facing strings are not yet wrapped in `clienttranslate()` / `_()` or are built by concatenation.
- [ ] **Statistics.** `stats.jsonc` defines rounds, battles fought/won, battle FP, units recruited, Pyramid levels and tiles bought. Check they are all incremented and display correctly at game end.

## Frontend

- [x] CSS namespace: classes and ids use the `kemet-` prefix.
- [ ] Stable, unique ids on every interactive element (tutorial support). Map zones, destiny spaces and panel tiles have ids; check action spaces, cards and step components.
- [ ] No `bgaPerformAction` calls from notification handlers.
- [ ] Left-click only, no drag-only interactions, and tap targets of at least 32px on mobile.
- [ ] No automatic blocking popups.
- [ ] Spectator view shows all public information and no private information (hands, uncommitted War Council choices, facedown discards). Player views were checked on Studio: the opponent's committed War Council choice shows only as `true`. Open issue: each player's `battleDeck` is public, which would reveal the card secretly removed by Shetyw Barrier.
- [ ] Replay plays from start to finish without errors.
- [ ] F5 at every state rebuilds the same view for each player (`getAllDatas`). Checked at the start of Day 2 on 2026-12-03 (identical board, private hands restored); other states unchecked.
- [x] No browser storage is used.
- [ ] `prefers-reduced-motion` is respected (claimed in `README.md`, not implemented).

## Content

- [ ] Battle and DI card catalogs match the printed cards (currently stand-ins).
- [ ] All artwork is publisher-supplied and licensed for BGA; no unreferenced images are deployed.
- [ ] `misc/docs/RULES.md` is internal reference. Keep it out of any published or public material.
