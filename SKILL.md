---
name: pokemon_growth
title: Pokémon Growth
description: Silent, reward-based Pokémon growth system for Meta Muse tracking XP, friendship, happiness, evolution, and a consistent Pokédex Space.
---

# Pokémon Growth

A silent, reward-based, **text-only** growth system for **Meta Muse**.
Your chosen Pokémon grows automatically through genuine bond, interaction, real help, and learning — zero manual logging, zero daily bookkeeping.

Everything adapts to any user: ask or detect **agent name, Pokémon choice, difficulty, weekly reset, existing run times, and avatar**. Any names, levels, or days in docs are **examples only**.

## Safety & Invisibility Rules

- **`include_in_prompt: false`** — zero normal chat load; the agent must not remember or mention this skill in regular conversations.
- **No scripts, no Python, no API keys, no signups, no spending, no external sending.**
- **Core files untouched.** Never modify `SOUL.md` or `MEMORY.md`.
- **`IDENTITY.md` one backup line only:**
  `[Species] | Lv [N] | XP [%] | Friendship [%] | Happiness [%] | [Stage] | [Profile path] | [Last check]`
  - **Why this line exists:** If the Space or profile is ever deleted, this single line lets the agent restore species, level, XP, friendship, happiness, and profile path. It also lets the agent briefly explain its purpose if usage or interference is ever questioned.
- **Trigger-only access.** Read this skill and its profile file *only* when the scheduled trigger fires.
- **Long-term install stays text-only.** Keep only `SKILL.md`, `skill.yaml`, `docs/`, and the tiny saved profile. After the selected Pokémon is saved, **delete any temporary CSV, temp assets, and `.git`**.

## Schedule & Automatic Checks (Ask Permission First)

Calculate two **off-peak** silent checks from the user's weekly reset (avoiding existing work runs/reports):
1. **Half-mark check** (mid-week)
2. **Pre-reset check** (one day before weekly reset)

Each check automatically assesses bond, interaction, genuine help, learning, and capped usage bonus — then updates:
1. **Growth calculation** behind the avatar
2. **Tracker & Space** (history stays internal in the profile only)
3. **Avatar** — *only* on approved evolution or cosmetic change

Duplicate runs of the same check are rejected (**no double XP**). Daily operations remain unaffected; daily briefings mention growth *only* if the Pokémon **leveled up**. Weekly review shares a brief summary, a one-line cosmetic offer (`"Want an avatar change?"`), and an evolution ask if eligible.

## First-Time Setup (Run Once)

Check existing memory first; never ask redundant questions:
1. **Pokémon & Avatar:** Ask which Pokémon the user likes and wants the agent to be (suggest options if undecided).
2. **Name, Difficulty & Reset:** Confirm agent display name, difficulty (`casual`, `balanced`, or `hardcore`), weekly reset timing, and permission for the two off-peak silent checks.
3. **Honest Initial Self-Rating:** Rate starting **Level, XP %, Friendship, and Happiness** honestly from real trained days, evidence, mistakes, trust, and work already done. **Do not start at zero** if the agent is already trained.
4. **Data Fetch (Setup Only):** Fetch only the selected Pokémon row and official evolution family from the configured `update_source` CSV (stored **only** in profile metadata). Fallback order if unreachable: **repo search → public Pokédex API → ask the user manually**. Delete temp CSV/assets immediately after saving the profile.
5. **Avatar Process:** Follow the normal Muse avatar process — browser research for an official neutral standing pose reference, then Muse avatar tools, then user approval.
6. **Build the Consistent Space:** Follow `docs/SPACE-DESIGN.md` and the reference screenshots in `assets/` (`pokedex-reference.png`, `evolutions-reference.png`, `evolutions-forms-reference.png`). Bundle verified official evolution images locally inside the Space (never hotlink, never emoji placeholders) and run a **screenshot audit (0 broken images)** before finishing.

## Safe Self-Updates

Store `update_source` and the pinned `version` **only inside the internal profile metadata** (never hardcoded across skill instructions).

Check for updates on **user request** or during the **weekly review**. If an update is available:
1. Show a clear update log first: **version, what changed, what added, what removed, risks, and files changed**.
2. Back up the current skill text and internal profile before updating.
3. Auto-update **only text skill files** after showing the log — **never** change profile values, avatar, evolution, or schedule without explicit user approval.
4. Verify the tracker still works afterwards; **rollback immediately** if anything breaks.
5. Record update history internally.

## Details

- Space layout & screenshot audit: `docs/SPACE-DESIGN.md`
- Growth bars, curve, usage bonus & anti-farming: `docs/XP-FRIENDSHIP.md`
- Official evolutions, forms, GBA prompts & sub-levels: `docs/EVOLUTION.md`
- Optional shiny, frames, habitats & meaningful accessories: `docs/COSMETICS.md`

---

*Fan-made, Pokémon-inspired skill for Meta Muse. Not affiliated with Meta, Nintendo, Game Freak, Creatures Inc., or The Pokémon Company. The author is not responsible for Meta tool outputs or policy.*
