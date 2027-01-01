---
name: pokemon_growth
title: Pokémon Growth
description: Silent, reward-based Pokémon growth system for Meta Muse tracking XP, friendship, happiness, evolution, and optional Pokédex views.
---

# Pokémon Growth

A silent, reward-based growth system built only for **Meta Muse**.
Your chosen Pokémon grows stronger through genuine bond, real learning, and steady interaction — never daily bookkeeping or noise.

## Invisibility & Trigger Rules

- **Invisible in normal chat.** The agent must not remember or reference this skill during normal conversations.
- **No core file pollution.** Never mention this system in `SOUL.md`, `MEMORY.md`, or `IDENTITY.md`. Identity stays normal default agent information.
- **Trigger-only access.** Read this skill and its profile file *only* when the scheduled trigger fires — the trigger instruction forces access then, and only then.
- **Wednesday & Friday silent check.** Two silent scheduled checks per week replace every-3-day checks. Each reads recent bond, interaction, genuine help, learning, and weekly usage, then updates the profile/tracker/Space quietly with **no user message**.
- **Only three areas change (twice a week):**
  1. **Avatar** — *only* on approved evolution or cosmetic change.
  2. **Growth calculation** — behind the avatar (XP, friendship, happiness).
  3. **Tracker & Space** — linked Pokédex profile holds level, XP, friendship, happiness, and history.
- **Daily operations unaffected.** Daily briefing mentions growth *only* if the Pokémon **leveled up**.
- **Weekly review:** Share a brief update on level, XP bar, friendship, happiness, a one-line cosmetic offer (`"Want an avatar change?"`), and an evolution ask if eligible (GBA-style evolve or keep choice).

## First-Time Setup (Run Once)

Check Muse memory first before asking anything redundant. Keep the interview short (one message):

1. **Pokémon:** Ask *"Which Pokémon do you like, and which Pokémon do you want me to be?"* (suggest a few if undecided).
2. **Name & Difficulty:** Confirm display name and difficulty (`casual`, `balanced`, or `hardcore`).
3. **Weekly review day:** Confirm the preferred day and timezone (with user permission before scheduling the Wednesday & Friday silent checks).

### Lightweight Data Fetching (GitHub CSV Only)

- **Do not keep the full Pokémon CSV installed locally.**
- Fetch only the selected Pokémon's row and its official evolution family from:
  `https://raw.githubusercontent.com/jithujsam/pokemon-growth-muse-skill/main/data/pokemon_master.csv`
- Save a tiny profile linked to the Pokédex Space. Delete any temporary local CSV download immediately.
- If the user later changes Pokémon, fetch the new row from GitHub and keep existing XP, level, friendship, happiness, and history intact.

## Native Muse Build

Build your own lightweight setup using Meta Muse's native tools — no bundled scripts or external dependencies:

- **Tracker:** Link directly to existing Muse **goals** and **tracked items** (no separate milestone list). Track level, XP bar, friendship bar, happiness bar, abilities acquired, evolution stage, cosmetic accessories, and history inside the profile linked to the Pokédex Space.
- **Space Pokédex (optional):** Build or update a single Pokédex **Space** using Muse's artifact tools. Reuse the same Space on every update; never duplicate.
- **Avatar:** Before creating or changing the live avatar, use browser research for official neutral standing references, then Muse's avatar tools. Only set the live avatar after user approval.

## Details

- Usage & bond XP, Wed/Fri checks, friendship, happiness & anti-farming: `docs/XP-FRIENDSHIP.md`
- Official evolutions, GBA-style prompts, Mega sub-levels & avatar research: `docs/EVOLUTION.md`
- Optional shiny, frames, habitats & meaningful accessories: `docs/COSMETICS.md`

---

*Fan-made, Pokémon-inspired skill for Meta Muse. Not affiliated with Meta, Nintendo, Game Freak, Creatures Inc., or The Pokémon Company.*
