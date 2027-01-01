# Meta Muse Space Integration

Meta Muse includes **Space**, a built-in feature for creating web apps. When **Pokémon Growth** is installed in Meta Muse, the goal is for the agent to automatically scaffold a dedicated **Pokédex Space** — giving the user a clean, interactive web app showing their Pokémon avatar, achievements, milestone progress bars, evolution chain, look/card studio, badges, and weekly timeline.

## Automatic Space Setup Flow

1. Run the short **onboarding interview** (`python3 ~/workspace/custom-skills/pokemon_growth/scripts/pokedex.py interview`) — ask which Pokémon the user likes/wants, role & goals, tracking cadence, **difficulty mode** (`casual` / `balanced` / `hardcore`), and any preferred pose/card inspirations.
2. Use the Meta Muse **browser** to verify the selected species and calm, standing, camera-facing pose, then record it with `browser-verify --url <https-url>`. Never set `browser_verified` or `pose_verified` to `true` unless the check actually happened.
3. Update the **live Muse avatar**:
   - Call `avatar.create` (new/replacement) or `avatar.edit` (restyle existing) with a calm, neutral, standing, camera-facing pose preserving official species design.
   - Show the candidates and wait for the user to pick one.
   - Only then call `avatar.set`. After it succeeds, run `avatar-confirm --profile-dir ~/workspace/pokemon-growth/pokedex/<agent-id> --source avatar.set`.
   - Never claim the live avatar is updated based on an official artwork URL in `profile.json`.
4. If the species isn't in `data/species_catalog.json`, fetch a verified entry from PokéAPI:
   ```bash
   python3 ~/workspace/custom-skills/pokemon_growth/scripts/fetch_species.py "<species>" \
     --out ~/workspace/pokemon-growth/species/<species>.json
   ```
5. Initialise the agent profile **outside the skill repo** (passing `--focus` so personalised starting milestones are seeded in `achievements.json`):
   ```bash
   python3 ~/workspace/custom-skills/pokemon_growth/scripts/pokedex.py init \
     --root ~/workspace/pokemon-growth/pokedex \
     --agent-id <agent-id> \
     --name "<Agent Name>" \
     --species "<Species>" \
     --difficulty <casual|balanced|hardcore> \
     --focus "<User Goal>" \
     --render
   ```
6. **Create the real Meta Muse Space:**
   - Local `pokedex.html` is **only an export/fallback**, never the Space itself.
   - Call `artifact.list` first so an existing Pokédex Space is **reused** (not duplicated), including after restarts.
   - If none exists, create it with `artifact.create_web_static` or `artifact.create_web_fullstack`.
   - Only **after** creation succeeds, run:
     ```bash
     python3 ~/workspace/custom-skills/pokemon_growth/scripts/pokedex.py space-link \
       --profile-dir ~/workspace/pokemon-growth/pokedex/<agent-id> \
       --space-id <returned-slug-or-id>
     ```
     This stores `space_id` and flips `sync_status` to `"synced"`.

## Ongoing Sync

Whenever a milestone, XP, evolution, cosmetic, or weekly review changes:

1. Update the local JSON source of truth (`profile.json`, `achievements.json`, `weekly-reviews.json`).
2. Run `python3 ~/workspace/custom-skills/pokemon_growth/scripts/pokedex.py render --profile-dir ~/workspace/pokemon-growth/pokedex/<agent-id>` to refresh the export/fallback `pokedex.html`.
3. Update the **same** linked Meta Muse Space using `artifact.edit` (never create a new Space each time).
4. For approved evolution or cosmetics, repeat `avatar.create`/`avatar.edit` → user approval → `avatar.set` → `avatar-confirm` before updating the profile.

## Visual & Accessibility Guarantees

- Zero external build step (single self-contained HTML file).
- Zero bundled copyrighted images (links official `pokemon.com` artwork and Pokémon HOME neutral renders with a neutral Pokéball SVG fallback when offline).
- Accessible text badges for every status and difficulty tier — never relying on colour alone.
