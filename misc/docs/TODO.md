# Active work

Last updated: 2026-12-03. A checkbox means verified against the evidence stated, not merely implemented.

- [x] Replace raw `shuffle()` with `CoreGame::shuffled()` on `bga_rand()` (2026-12-03; lint and a 60,000-run distribution check passed locally; deployed).
- [x] Studio smoke test, 2 players, table #1012484 (2026-12-03): starter tiles, Day 1 turns, a battle with recall/retreat/stay, the Equilibrium end of Day, Night, Destiny and the start of Day 2, with extra time at each hand-off and F5 at Day 2.
- [x] Fix stalls when entering `BattleAftermath`, `BattleWound`, `NightPowers` and `Destiny`: the active player was changed in `onEnteringState()`, which BGA ignores (found on Studio table #1011484, where the battle loser could not act; fixed with `CoreGame::activate()` and verified on #1012484).
- [ ] Exercise `BattleWound` (Divine Wound), `NightPowers` (Vision, Hand of God) and Spy on Studio.
- [ ] Stop sending `battleDeck` publicly: it reveals the card removed in secret by Shetyw Barrier.
- [ ] Replace the stand-in Battle and DI card catalogs with the printed cards, and the provisional Wrryt Storm / Shetyw Barrier values, once the card data is supplied.
- [ ] Let players choose their starting city instead of assigning it automatically.
- [ ] Allow more than one battle per action where the rules require it (Recruit into several Districts, Reinforcement Prayer).
- [ ] Check the reduced route graph, harbors and walls against the printed board.
- [ ] Verify the setup values marked unverified in `RULES.md` (starting PP, Pyramids, DI deck) against the rulebook.
- [ ] Stop deploying unused `img/prototype-hero.jpg`, `prototype-poster.jpg` and `prototype-power-art.jpg` (remove them or move them out of `img/`).
- [ ] Implement `prefers-reduced-motion`, or remove the claim from `README.md`.
- [ ] Run a live Studio test of full games at 3, 4 and 5 players through the 9-FP win.
- [ ] Verify F5, spectator view, zombie turns and replay on a Studio table.
- [ ] Verify mobile layout, tooltips, dark mode and the color-symbol preference in a browser.
- [ ] Close the open items in `BGA_CHECKLIST.md`.

## Current task template

- State or mechanic:
- Expected behavior and reproduction:
- Code and data affected:
- Local verification and result:
- Deployed files and date:
- Studio verification and result:
- Remaining issue or next task:
