# Ascension HQ — open source modules

A local-first, single-player web dashboard that turns real-life tasks into a
game-style progress system: quests, levels, XP, a small world map, a character
screen, and a wardrobe/simulator. Everything runs in the browser; there is no
account, cloud database, or tracking.

This repository contains the reusable source modules only. The personalized
dashboard build, saved state, and private assets are intentionally not
included. Nothing here can read or transmit personal data.

## Contents

- `hq-ui.js`, `hq.css`, `hq-polish.css` — core dashboard UI and styles
- `limitless-*` — local quest ranking and UI
- `action-first-*`, `galaxy-*`, `simulator-*`, `development-engine-*` — optional views
- `build.py` — assembles the modules into a single HTML page from local base and module inputs
- `hq_backend.py` — optional loopback-only state backend
- `test-development-engine.cjs` — development-engine unit tests
- `test-development-browser.py`, `limitless-browser-check.py`, `test-ui-fixture.html` — module-level browser interaction checks

## Design notes

- This checkout does not include the private base template or all module inputs required by `build.py`; it cannot generate the personalized dashboard on its own.
- The browser fixture hosts selected public modules for isolated interaction checks; it is not the generated dashboard.
- Earned XP is kept separate from evidence of real-world actions.
- Exploration and outfit preview are sandboxes; they never write to the save.
- Quests, levels and XP rules are deliberately simple and local.
- No external API calls, analytics, or credential storage.

The browser checks require a local Chrome or Edge installation. Set
`HQ_TEST_BROWSER` to its executable path when the default Windows path does not
apply.

## License

MIT.
