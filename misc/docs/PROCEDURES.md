# Development procedures

Work from the repository root. Inspect `git status --short` before editing and preserve existing changes. Read the relevant `CoreGame` rule method, its state class and the client step in `Game.js` before changing a mechanic.

## Check locally

On this Windows workstation, PHP 8.3 is installed natively (winget); WSL is not installed. BGA runs PHP 8.4, so avoid 8.4-only syntax until the local PHP is upgraded.

```powershell
php -l modules/php/CoreGame.php
node --check modules/js/Game.js
```

Lint every modified PHP file. There is no test suite in the repository. To exercise rule logic, write a throwaway script outside the repo (for example in a temp folder) that defines stub `Bga\GameFramework\Table` and `UserException` classes and a `clienttranslate()` function, requires `PrototypeRules.php` and `CoreGame.php`, builds a state and calls rule methods directly. Do not commit it or deploy it.

Do not run `npm run build`: it compiles the stale template in `src-disabled/` paths and would overwrite `Game.js` and the CSS.

## Sync to BGA Studio

`tools/deploy-bga.sh` uploads over SFTP to `1.studio.boardgamearena.com:2022`, remote directory `/kemetbloodandsands`, with the key `~/.ssh/id_rsa_bga`. Override any of these with `BGA_SFTP_HOST`, `BGA_SFTP_PORT`, `BGA_SFTP_USER`, `BGA_SFTP_KEY` and `BGA_SFTP_DIR` rather than editing the script. Never put key contents or credentials in the repository.

- Automatic: the PostToolUse hook in `.claude/settings.json` runs `tools/deploy-bga.sh --hook` after every Edit/Write and uploads that file if it is deployable.
- Targeted, for files changed any other way (shell edits, generated images, `git checkout`):

```powershell
bash tools/deploy-bga.sh modules/php/CoreGame.php modules/js/Game.js
```

- Full payload: `bash tools/deploy-bga.sh` with no arguments.

Deployable paths are the root config files, `kemetbloodandsands.css`, `modules/js/*.js`, `modules/php/*.php`, `modules/php/States/*.php`, `img/*.jpg` and `img/*.png`. Everything else (`misc/`, `tools/`, `src-disabled/`, docs, PDFs) is skipped. Add new PHP subfolders or asset types to `deployable()` and the full-payload list in the script. The VS Code SFTP extension (`.vscode/sftp.json`, gitignored) also uploads on save; never commit it. Confirm the script printed `Deployed to BGA Studio`; an upload does not by itself prove that a live table has run the new code.

## Reload and inspect

After server or state changes, refresh the Studio table and exercise the affected transition. Start a fresh test table when setup, options, `dbmodel.sql`, state ids or the shape of the state document changed: an existing table keeps its old JSON and current state. Reload the browser after client/CSS changes, with a hard refresh if cached assets persist.

Inspect the Studio interface for server errors and the browser console/network panel for client errors and failed actions. Capture the table, state, action, error reference and reproduction before changing code. Use the Studio-provided log and database pages; there is no verified shell or log path on the server. Save the `kemet_state` row before editing a table's data by hand.

## Verify a change

Lint, deploy, then reproduce the affected action in Studio with every player's view, including F5 in each view and a spectator view when hidden information is involved. Record the result and any untested boundary in `TODO.md`. Commit only when asked, on `main`, and push to `origin main` right after.
