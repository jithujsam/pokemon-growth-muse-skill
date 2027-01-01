---
name: pokemon_growth
title: Pokémon Growth
description: Silent, reward-based Pokémon growth system for Meta Muse tracking XP, friendship, happiness, evolution, and optional Pokédex views.
---

# Pokémon Growth

A silent, reward-based growth system built only for **Meta Muse**.
Your chosen Pokémon grows stronger through genuine bond, interaction, real help, and learning — never daily bookkeeping or noise.

## Invisibility & Trigger Rules

- **Invisible in normal chat.** The agent must not remember or reference this skill during normal conversations.
- **Core files untouched.** No mention in `SOUL.md` or `MEMORY.md`.
- **`IDENTITY.md` backup line only.** Keep one small backup line:
  `Species | Lv | XP bar | Friendship | Happiness | Evolution stage | Profile path | Last check`
- **Trigger-only access.** Read this skill and its profile file *only* when the scheduled trigger fires — the trigger instruction forces access then, and only then.
- **Only three areas change (twice a week):**
  1. **Avatar** — *only* on approved evolution or cosmetic change.
  2. **Growth calculation** — behind the avatar (XP, friendship, happiness).
  3. **Tracker & Space** — linked Pokédex profile holds level, XP, friendship, happiness, abilities, evolution, accessories, and history.
- **Daily operations unaffected.** Daily briefing mentions growth *only* if the Pokémon **leveled up**.
- **Weekly review:** Share a brief update on level, XP bar, friendship, happiness, a one-line cosmetic offer (`"Want an avatar change?"`), and an evolution ask if eligible (GBA-style evolve or keep choice).

## First-Time Setup (Run Once)

Check Muse memory first before asking anything redundant. Keep the interview short:

1. **Pokémon:** Ask *"Which Pokémon do you like, and which Pokémon do you want me to be?"* (suggest a few if undecided).
2. **Name & Difficulty:** Confirm display name and difficulty (`casual`, `balanced`, or `hardcore`).
3. **Schedule permission:** Ask permission to create two silent weekly checks — **mid-week** and **one day before weekly reset** (e.g., **Wednesday & Friday**).

### Lightweight Data Fetching (GitHub CSV Only)

- **Do not keep the full Pokémon CSV installed locally.**
- Fetch only the selected Pokémon's row and its official evolution family from:
  `https://raw.githubusercontent.com/jithujsam/pokemon-growth-muse-skill/main/data/pokemon_master.csv`
- Save a tiny profile linked to the Pokédex Space. Delete any temporary local CSV download immediately.
- If the link breaks, fall back in order: **repo search → PokéAPI → ask the user manually**.
- If the user changes Pokémon later, fetch the new row from GitHub and keep existing XP, level, friendship, happiness, and history intact.

## Native Muse Build

Build your own lightweight setup using Meta Muse's native tools — no bundled scripts or external dependencies:

- **Tracker:** Profile linked to the Pokédex Space, using existing Muse **goals** and **tracked items** as context (no milestones, no daily bookkeeping). Track level, bars, abilities, evolution, accessories, and history.
- **Space Pokédex (optional):** Build or update a single Pokédex **Space** using Muse's artifact tools. Reuse the same Space on every update; never duplicate.
- **Avatar:** Follow the same normal Muse avatar process as when a user asks for a Charmander avatar — browser research for an official neutral standing pose reference, then Muse avatar tools, then user approval. No special copy instruction, no avoid-copy instruction, no forced different look.

## Details

- Schedule, usage & bond XP, redundancy & curve: `docs/XP-FRIENDSHIP.md`
- Official evolutions, 16–21 / +20 gap, GBA prompts & sub-levels: `docs/EVOLUTION.md`
- Optional shiny, frames, habitats & meaningful accessories: `docs/COSMETICS.md`

---

*Fan-made, Pokémon-inspired skill for Meta Muse. Not affiliated with Meta, Nintendo, Game Freak, Creatures Inc., or The Pokémon Company. The author is not responsible for Meta tool outputs or policy.*
