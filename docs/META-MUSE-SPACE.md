# Meta Muse Space Integration

Meta Muse includes **Space**, a built-in feature for creating web apps. When **Pokémon Growth** is installed in Meta Muse, the goal is for the agent to automatically scaffold a dedicated **Pokédex Space** — giving the user a clean, interactive web app showing their Pokémon avatar, achievements, milestone progress bars, evolution chain, look/card studio, badges, and weekly timeline.

## Automatic Space Setup Flow

1. Run the short **onboarding interview** (`python3 scripts/pokedex.py interview`) — ask which Pokémon the user likes/wants, role & goals, tracking cadence, **difficulty mode** (`casual` / `balanced` / `hardcore`), and any preferred pose/card inspirations.
2. Use the Meta Muse **browser** to verify the selected species and locate a **calm, neutral, standing, camera-facing official portrait** (never mid-move or mid-attack action frames).
3. Initialise the agent profile:
   ```bash
   python3 scripts/pokedex.py init \
     --root pokedex \
     --agent-id <agent-id> \
     --name "<Agent Name>" \
     --species "<Species>" \
     --difficulty <casual|balanced|hardcore> \
     --focus "<User Goal>" \
     --render
   ```
4. This outputs `pokedex/<agent-id>/pokedex.html` (the self-contained Pokédex Space web app) and `pokedex/<agent-id>/space-manifest.json`.
5. **Create the Meta Muse Space:**
   - Check whether a Space already exists for this `<agent-id>`.
   - If none exists, create a new Meta Muse Space titled from `space-manifest.json` (`"{Agent Name}'s Pokédex — {Species}"`) using `pokedex.html` as the web app entry point.
   - If a Space already exists, ask before replacing or updating it so unrelated user Spaces are never touched.
   - Store the returned `space_id` back in `profile.json -> muse_space.space_id` and set `sync_status: "synced"`.

## Ongoing Sync

Whenever a milestone advances, completes, an evolution is approved, a difficulty mode changes, or a weekly review runs:

1. Run `python3 scripts/pokedex.py render --profile-dir pokedex/<agent-id>`.
2. Publish the updated `pokedex.html` into the agent's linked Meta Muse Space.
3. Keep `profile.json`, `achievements.json`, and `weekly-reviews.json` as the portable source of truth inside the agent's folder.

## Visual & Accessibility Guarantees

- Zero external build step (single self-contained HTML file).
- Zero bundled copyrighted images (links official `pokemon.com` artwork and Pokémon HOME neutral renders with a neutral Pokéball SVG fallback when offline).
- Accessible text badges for every status and difficulty tier — never relying on colour alone.
