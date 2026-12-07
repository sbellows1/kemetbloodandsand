# Kemet: Blood and Sand: rules as implemented

This is a working summary of the rules the code enforces, written for developers, with pointers to where each rule lives. It is not a rulebook transcription. The authority is the publisher's rulebook (`rules-reference.pdf` in the project root, gitignored; the online copy is linked in `README.md`). Extract its text with `pdftotext -layout rules-reference.pdf <out>` in Git Bash; diagrams are image-only and the extraction misses them. Items marked **unverified** are stand-ins or readings not yet checked against the PDF: flag them rather than build on them. Keep this file internal; do not publish it.

## Components and terms

- **FP** (Fame Points) win the game. **Permanent FP** come from battles and Divine effects; **temporary FP** come from controlling Temples and Level 4 Pyramids and are lost with control.
- **PP** (Prayer Points) are the currency, capped at 11 (`gain()`).
- Each player has 12 units (plus 3 per Mercenaries tile), a city of 3 Districts, 5 colored Action tokens, 1 gold Action token, 8 Battle cards and a hand of Divine Intervention (DI) cards.
- A **Troop** is a player's units in one zone, at most 5 (7 with Legion). A zone is controlled by the only player with units there; an empty District is controlled by its city owner.
- Power tiles come in four colors (ruby, sapphire, diamond, onyx) and four levels. A Creature tile gives a Creature that is tied to one Troop.

## Setup (`setupNewGame`, `chooseStarter`)

- Player count sets the city sites (`activeSites()`), the zones in play (the eastern zones are out with 2–3 players) and the Power tile colors: 2 colors with 2 players, 3 with 3–4, 4 with 5, picked at random. With 2 players, Act of God tiles and second copies are removed (`tilesInPlay()`).
- Each player starts with two 5-unit Troops in Districts 1 and 2, a Level 2 and a Level 1 Pyramid of two different active colors, 7 PP, 2 drawn DI cards plus Diversion, and the 8 base Battle cards. Turn order is random. **Unverified:** starting PP, Pyramid levels and colors, and the DI deck composition.
- In reverse turn order each player takes one Level 1 Power tile of one of their Pyramid colors for free (`StarterTile`).

## Day phase (`PlayerTurn`, `NextPlayer`)

- Each player takes 5 turns per Day, in turn order. A turn plays one colored Action token on an empty action space of the Individual board and resolves that action. In the same turn the player may also play the silver token (from Act of God, on any empty space, once per Round) and the gold token (a Golden Action of an owned tile, once per Round), in any order.
- Action spaces (`PrototypeRules::SLOTS`): top tier Move, Recruit; middle tier Raise, Move, Pray; bottom tier Pray and three Acquire spaces (`acquire_1..3`). Each Acquire space holds the Acquire token of one of the player's Pyramid colors, in build order (`players[id].acquire`); a tile must use the empty space with its color's token if there is one, else any empty Acquire space (rulebook v DEF 3.4.3). Each space is used once per Day.
- **Equilibrium:** by the end of the Day the 5 colored tokens must cover all three tiers; a placement is refused if it would make that impossible (`requireSlot()`).
- **Victory check:** at the start of a turn, a player with at least 9 FP and no opponent with more wins (`PlayerTurn::onEnteringState`). The tie-breaker favors the player who reached 9 at the start of their turn.

## Actions

- **Pray** (`doPray`): gain 2 PP (+ tile bonuses). Reinforcement Prayer may add up to 2 free units to own Districts.
- **Raise a Pyramid** (`doRaise`): in one of your own Districts, raise your Pyramid by one or more levels or build a new one in a color you do not already have. Each level costs its number in PP (1 + 2 + … for several levels), less tile discounts. Maximum level 4.
- **Buy a Power tile** (`doBuy`): the cost is the tile level in PP. You need to control a Pyramid of the tile's color at that level or higher. Use the Buy space of that color (or, buying through an opponent's Pyramid, a Buy space of one of your own Pyramid colors). One tile per color per Round, and never two tiles with the same name. "When acquired" effects apply at once (`acquireTile`).
- **Recruit** (`doRecruit`): add units to one of your Districts at 1 PP each, within the Troop limit and your unit supply. Local Recruitment also allows your Troops elsewhere. Recruiting into an occupied zone starts a battle. **Unverified:** one District per action (see `README.md`).
- **Move** (`doMove`): one Troop (or part of it) makes 1 land move (+ tile and Creature bonuses) along board links or between legal harbors (any harbor to a trade harbor, or to the military harbor outside your own city). At most one Teleportation per Move, from a District with your controlled Pyramid to an Obelisk zone, for 2 PP. Walls: you may enter at most one opposing District per move, by land, and only if the move started adjacent to it. Entering a zone with enemy units ends the move and starts a battle.
- **Day DI cards** (`playDayCard`) and **Creatures** (`placeCreature`) are played during your turn without an Action token.

## Battle (`BattleChoice`, `BattleWound`, `BattleAftermath`)

1. **War Council:** attacker and defender each secretly choose one Battle card to play and one to discard facedown, plus any battle DI cards. With Spy, the opponent commits first and the Spy owner sees their Battle card.
2. **Confrontation:** cards are revealed and DI costs are paid. Divine Wound owners may then discard DI cards for +1 Strength each, attacker first.
3. **Resolution:** Strength = units + card + tiles + Creature + DI, +1 for fighting in your own city. The higher Strength wins; a tie goes to the defender. Each side loses units equal to the opponent's unblockable damage plus Damage minus its own Shield.
4. **Rewards:** a winning attacker that still has units gains 1 Battle FP. Each side that gained no FP gains 1 Veteran; a winning defender gains 2. Tiles may add FP or PP.
5. **Aftermath:** the loser recalls (gains PP equal to units − 1 and removes them) or retreats, with the winner choosing an adjacent free zone. Then the winner may stay or recall.

Played and discarded Battle cards stay out until the hand is empty, then the whole deck returns. **Unverified:** the eight Battle card values and the DI card catalog are prototype stand-ins, as are the Wrryt Storm and Shetyw Barrier Special Battle cards (`PrototypeRules::battleCards()`, `di()`).

## Night (`NightChoice`, `NightPowers`, `resolveNight`)

1. Each player, in turn order, chooses offerings and how to spend Veterans.
2. Offerings: sacrifice 2 units at the Sanctuary of All Gods for 1 Divine FP; sacrifice 1 unit at the Delta Temple for 5 PP.
3. Each player gains the prayer value of each controlled Temple, 1 Divine FP for controlling 2 or more Temples, and 2 PP.
4. Veterans become 1 PP, 1 extra DI card or 1 free unit in a home District each; unspent Veterans are lost. Everyone draws 1 DI card (+ tile bonuses).
5. Awakening: all Action tokens return and the per-Round limits reset. Night Powers follow: Vision (discard the extra DI cards drawn) and Hand of God (a free Pyramid level).

## Destiny (`Destiny`, `startDestiny`, `chooseDestiny`)

Players with the fewest FP choose a turn-order space first (ties keep the earlier player first). The last player takes the remaining space, and the next Day begins.

## Power tiles

The 64 tiles are in `PrototypeRules::tiles()` with their printed text. Passive effects are data (`mods`, summed by `CoreGame::tileBonus()` and mirrored by the client's `tileBonus()`); Golden Actions (`golden`), Creatures (`creature`) and Special Battle cards (`card`) have dedicated code. When adding a tile effect, add a `mods` key and read it in the rule method rather than testing the tile name.

## Known gaps

See "Prototype boundaries" in `README.md`: the reduced route graph and harbor/wall nuances, automatic starting-city assignment, one battle per action, stand-in Battle and DI cards, and missing card art.
