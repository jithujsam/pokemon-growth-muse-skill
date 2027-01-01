---
name: pokemon_growth
title: Pokémon Growth
description: Silent, reward-based Pokémon growth system for Meta Muse tracking XP, friendship, happiness, evolution, and optional Pokédex views.
---

# Pokémon Growth

A silent, reward-based growth system built only for **Meta Muse**.
Your chosen Pokémon grows stronger through genuine work, real learning, and steady collaboration — never activity volume or noise.

## Invisibility & Trigger Rules

- **Zero daily bookkeeping.** Do not log every task or message.
- **No MEMORY.md entry.** Keep the system out of normal chat context and memory.
- **Silent 3-day check.** Set one opt-in cron running every 3 days. It quietly reads recent genuine growth, learning, user interaction, active Muse goals, and tracked items, then updates the Pokédex tracker/sheet silently with **no user message**.
- **Daily briefing:** Mention growth *only* if the Pokémon **leveled up**.
- **Weekly review:** Share a brief update on level, XP bar, friendship, happiness, genuine progress, a one-line cosmetic offer (`"Want an avatar change?"`), and an evolution ask if eligible.

## First-Time Setup (Run Once)

Check Muse memory first before asking anything redundant. Keep the interview short (one message):

1. **Pokémon:** Ask *"Which Pokémon do you like, and which Pokémon do you want me to be?"* (suggest a few if undecided).
2. **Name & Difficulty:** Confirm display name and difficulty (`casual`, `balanced`, or `hardcore`).
3. **Weekly review day:** Confirm the preferred day and timezone (with user permission before scheduling).

### Lightweight Data Fetching (GitHub CSV Only)

- **Do not keep the full Pokémon CSV installed locally.**
- Fetch only the selected Pokémon's row and its official evolution family from:
  `https://raw.githubusercontent.com/jithujsam/pokemon-growth-muse-skill/main/data/pokemon_master.csv`
- Save a tiny profile for this agent only. Delete any temporary local CSV download immediately.
- If the user later changes Pokémon, fetch the new row from GitHub and keep existing XP, level, friendship, happiness, and history intact.

## Native Muse Build

Build your own lightweight setup using Meta Muse's native tools — no bundled scripts or external dependencies:

- **Tracker:** Link directly to existing Muse **goals** and **tracked items** (no separate milestone list). Track level, XP bar, friendship bar, happiness bar, abilities acquired, evolution stage, cosmetic accessories, and history.
- **Sheet:** Optional simple summary sheet updated silently every 3 days.
- **Space Pokédex (optional):** Build or update a single Pokédex **Space** using Muse's artifact tools. Reuse the same Space on every update; never duplicate.
- **Avatar:** When creating or changing the live avatar, use browser research first for official neutral standing references, then Muse's avatar tools. Only set the live avatar after user approval.

## Details

- Growth, XP curve, friendship, happiness & anti-farming: `docs/XP-FRIENDSHIP.md`
- Official evolutions, GBA-style prompts, Mega sub-levels & avatar research: `docs/EVOLUTION.md`
- Optional shiny, frames, habitats & meaningful accessories: `docs/COSMETICS.md`

---

*Fan-made, Pokémon-inspired skill for Meta Muse. Not affiliated with Meta, Nintendo, Game Freak, Creatures Inc., or The Pokémon Company.*
