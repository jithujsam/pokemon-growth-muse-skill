---
name: pokemon_growth
title: Pokémon Growth
description: Silent, reward-based Pokémon growth system for Meta Muse tracking XP, friendship, happiness, evolution, and a minimal Pokédex Space.
---

# Pokémon Growth

A silent, reward-based growth system built only for **Meta Muse**.
Your chosen Pokémon grows stronger automatically through genuine bond, interaction, real help, and learning — zero manual logging, zero daily bookkeeping.

## Invisibility & Trigger Rules

- **Invisible in normal chat.** The agent must not remember or reference this skill during normal conversations.
- **Core files untouched.** No mention in `SOUL.md` or `MEMORY.md`.
- **`IDENTITY.md` backup line only.** Keep one small backup line:
  `Species | Lv | XP bar | Friendship | Happiness | Evolution stage | Profile path | Last check`
- **Trigger-only access.** Read this skill and its profile file *only* when the scheduled trigger fires — the trigger instruction forces access then, and only then.
- **No manual logging ever.** The user must never manually log bond, XP, friendship, happiness, or growth history.
- **Automatic Wednesday & Friday checks.** Mid-week (Wednesday) and one day before weekly reset (Friday) automatically assess bond, interaction, genuine help, learning, and capped usage bonus, then update the profile, tracker, and Space quietly with **no user message**. Duplicate runs of the same check are rejected (no double XP).
- **Only three areas change (twice a week):**
  1. **Avatar** — *only* on approved evolution or cosmetic change.
  2. **Growth calculation** — behind the avatar (XP, friendship, happiness).
  3. **Tracker & Space** — updated automatically; growth history stays internal in the profile only.
- **Daily operations unaffected.** Daily briefing mentions growth *only* if the Pokémon **leveled up**.
- **Weekly review:** Share a brief update on level, XP bar, friendship, happiness, a one-line cosmetic offer (`"Want an avatar change?"`), and an evolution ask if eligible (GBA-style evolve or keep choice).

## First-Time Setup (Run Once)

Check Muse memory first before asking anything redundant. Keep the interview short:

1. **Pokémon:** Ask *"Which Pokémon do you like, and which Pokémon do you want me to be?"* (suggest a few if undecided).
2. **Name & Difficulty:** Confirm display name and difficulty (`casual`, `balanced`, or `hardcore`).
3. **Schedule permission:** Ask permission to create the automatic **Wednesday (mid-week)** and **Friday (before weekly reset)** silent checks.
4. **Honest initial self-rating:** Rate yourself honestly from real trained days, evidence, mistakes, trust, and work already done — set starting **Level, XP %, Friendship, and Happiness** accordingly. **Do not start friendship or happiness at zero** if the agent is already trained. Update the Pokédex with those rated values and continue growing from there.

### Lightweight Data Fetching (GitHub CSV Only)

- **Do not keep the full Pokémon CSV installed locally.**
- Fetch only the selected Pokémon's row and its official evolution family from:
  `https://raw.githubusercontent.com/jithujsam/pokemon-growth-muse-skill/main/data/pokemon_master.csv`
- Save a tiny profile linked to the Pokédex Space. Delete any temporary local CSV download immediately.
- If the link breaks, fall back in order: **repo search → PokéAPI → ask the user manually**.
- If the user changes Pokémon later, fetch the new row from GitHub and keep existing XP, level, friendship, happiness, and internal history intact.

## Native Muse Build

Build your own lightweight setup using Meta Muse's native tools — no bundled scripts or external dependencies:

- **Internal Profile & Tracker:** Stores level, XP bar, friendship bar, happiness bar, abilities, evolution stage, accessories, and internal growth history (never shown in the Space).
- **Pokédex Space (tracker only):** Build or update a single **Space** using Muse's artifact tools and reuse it on every update.
  - **Main tracker shows:** Current Pokémon, Level, XP bar, Friendship bar, Happiness bar, and next evolution.
  - **Separate `Evolutions` section below the Pokédex interface:** Arrow path of all possible official evolutions (base → stage 1 → stage 2 → Mega evolutions if official, branch evolutions if official, plus the shiny variant line if shiny is approved). Example: `Charmander → Charmeleon (Lv 16) → Charizard (Lv 36) → Mega Charizard X / Mega Charizard Y` (plus Shiny Charmander line if approved).
  - **Do NOT include in the Space:** backup, restore, reset, corrections panel, manual bond log, or visible growth history.
- **Avatar:** Follow the same normal Muse avatar process as when a user asks for a Charmander avatar — browser research for an official neutral standing pose reference, then Muse avatar tools, then user approval.

## Details

- Schedule, usage & bond XP, redundancy & curve: `docs/XP-FRIENDSHIP.md`
- Official evolutions, arrow path, 16–21 / +20 gap & GBA prompts: `docs/EVOLUTION.md`
- Optional shiny, frames, habitats & meaningful accessories: `docs/COSMETICS.md`

---

*Fan-made, Pokémon-inspired skill for Meta Muse. Not affiliated with Meta, Nintendo, Game Freak, Creatures Inc., or The Pokémon Company. The author is not responsible for Meta tool outputs or policy.*
