# Meta Muse Space Integration

Meta Muse includes **Space**, a built-in feature for creating web apps. When **Pokémon Growth** is installed in Meta Muse, the goal is for the agent to automatically scaffold a dedicated **Pokédex Space** — giving the user a clean, interactive web app showing their Pokémon avatar, achievements, milestone progress bars, evolution chain, look/card studio, badges, and weekly timeline.

## Automatic Space Setup Flow

1. Run the short **onboarding interview** (`python3 ~/workspace/custom-skills/pokemon_growth/scripts/pokedex.py interview`) — ask which Pokémon the user likes/wants, role & goals, tracking cadence, **difficulty mode** (`casual` / `balanced` / `hardcore`), and any preferred pose/card inspirations.
2. Use the Meta Muse **browser** to verify the selected species and locate a **calm, neutral, standing, camera-facing official portrait** (never mid-move or mid-attack action frames). If the user asks you to "be this Pokémon", update your Meta Muse **avatar / identity tools** with user confirmation.
3. If the species isn't in `data/species_catalog.json`, fetch a verified entry from PokéAPI:
   ```bash
   python3 ~/workspace/custom-skills/pokemon_growth/scripts/fetch_species.py "<species>" \
     --out ~/workspace/pokemon-growth/species/<species>.json
   ```
4. Initialise the agent profile **outside the skill repo** so updates never clash with user data:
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
5. This outputs `~/workspace/pokemon-growth/pokedex/<agent-id>/pokedex.html` and `space-manifest.json`.
6. **Create the real Meta Muse Space:**
   - These files do **not** become a Space automatically.
   - Use Meta Muse's **Space / artifact tools** to create a new Space titled from `space-manifest.json` (`"{Agent Name}'s Pokédex — {Species}"`) using `pokedex.html` as the web app content.
   - If a Space already exists for this `<agent-id>`, ask before replacing or updating it.
   - Save the returned `space_id` into `profile.json -> muse_space.space_id` and set `sync_status: "synced"`.

## Ongoing Sync

Whenever a milestone advances, completes, an evolution is approved, a difficulty mode changes, or a weekly review runs:

1. Run `python3 ~/workspace/custom-skills/pokemon_growth/scripts/pokedex.py render --profile-dir ~/workspace/pokemon-growth/pokedex/<agent-id>`.
2. Push the updated `pokedex.html` to the linked Meta Muse Space using its saved `space_id`.
3. Keep `profile.json`, `achievements.json`, and `weekly-reviews.json` as the portable source of truth inside `~/workspace/pokemon-growth/pokedex/<agent-id>/`.

## Visual & Accessibility Guarantees

- Zero external build step (single self-contained HTML file).
- Zero bundled copyrighted images (links official `pokemon.com` artwork and Pokémon HOME neutral renders with a neutral Pokéball SVG fallback when offline).
- Accessible text badges for every status and difficulty tier — never relying on colour alone.
