# Incremental development plan

The game has a playable prototype. Treat the following as a verification sequence, not a claim that every item has passed live Studio testing. Pick one state or mechanic at a time: write the intended behavior and reproduction in `TODO.md`, check it against the rulebook PDF and `RULES.md`, read the corresponding `CoreGame` method, state class and client step, make a focused change, lint, deploy, and verify in Studio. Record evidence and remaining gaps before moving on.

1. **Setup:** player-count layouts, Power tile colors and market, starting units, Pyramids, PP and hands, starter tile choice in reverse order, and (still missing) the starting-city choice.
2. **Day turn:** colored, silver and gold tokens, the Equilibrium rule, space reuse across Days, end-turn conditions, and the 9-FP win check.
3. **Actions:** Pray, Raise, Buy (including buying through an opponent's Pyramid and duplicate stacks), Recruit and Move (land, harbor, Teleportation, walls, Khnum's Sphinx cost), with PP costs and discounts.
4. **Battle:** War Council secrecy and Spy, Confrontation and DI costs, Divine Wound, resolution and casualties, rewards and Veterans, recall/retreat/stay, Battle card cycling.
5. **Night and Destiny:** offerings, Temple income, Veteran spending, Awakening reset, Vision and Hand of God, turn-order selection.
6. **Power tiles:** each tile's effect against its printed text, Creatures, Golden Actions, Special Battle cards (once their real values are supplied).
7. **Catalogs:** replace the stand-in Battle and DI cards with the printed ones and record any change of behavior.
8. **Client quality:** mobile layout, tooltips, animations, dark mode, color-symbol preference, spectator view.
9. **Recovery and BGA standards:** F5 in every state, zombie turns, extra time, replay, translations, and the open items in `BGA_CHECKLIST.md`.

For each item, verify valid and invalid actions, server/client agreement (highlighting must match what the server accepts) and persistence across F5. Use a throwaway stub script for rule logic and a Studio table for framework, rendering and network behavior. Update this plan when scope or order changes.
