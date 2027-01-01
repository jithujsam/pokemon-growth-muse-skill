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
- **Long-term install stays text-only.** Keep only `SKILL.md`, `skill.yaml`, `docs/`, and the tiny saved profile.

## Schedule & Automatic Checks (Ask Permission First)

Calculate two **off-peak** silent checks from the user's weekly reset (avoiding existing work runs/reports):
1. **Half-mark check** (mid-week)
2. **Pre-reset check** (one day before weekly reset)

Each check automatically assesses **real evidence** — active days, meaningful tasks, learning, trust, corrections, and completed targets — then updates:
1. **Growth calculation** behind the avatar (usage bonus applies **only if a weekly limit is known and meaningful**; otherwise ignore usage completely)
2. **Tracker & Space** (history stays internal in the profile only)
3. **Avatar** — *only* on approved evolution or cosmetic change

Duplicate runs of the same check are rejected (**no double XP**). Daily operations remain unaffected; daily briefings mention growth *only* if the Pokémon **leveled up**. Weekly review shares a brief summary, a one-line cosmetic offer (`"Want an avatar change?"`), and an evolution ask if eligible.

## Exact First-Time Setup Order (Run Once)

Check existing memory first; never ask redundant questions. Follow these steps **in order**:

1. **Ask setup choices:** Pokémon choice (suggest options if undecided), agent display name, difficulty (**`easy`, `medium`, or `hard`** — easy grows XP/happiness/evolution faster; hard grows slower), starting choice (**start fresh at Level 1** or **calculate from past interaction**), weekly reset timing, and permission for the two off-peak silent checks.
2. **Propose weekly growth rule & get approval:** Create a short weekly growth rule based on how the user actually interacts (**active days, meaningful tasks, learning, trust, corrections, completed targets**). **User approves the rule.**
3. **Honest initial rating (if calculating):** Based on the overall interaction (trained days, evidence, trust, mistakes, work done), state what exact level, XP %, friendship, and happiness the agent honestly thinks it is (using `docs/XP-FRIENDSHIP.md` rubric — **reference values are examples only**). **Show reasoning and wait for user confirmation before saving.** Do not start friendship or happiness at zero if already trained.
3. **Fetch selected Pokémon row & forms:** Fetch only the selected Pokémon row and all official evolution/special forms (fallback order if unreachable: **repo search → public PokéAPI → ask the user manually**). Follow the normal Muse avatar process for the live avatar (browser research for official neutral standing pose → Muse avatar tools → user approval).
4. **Build Pokédex Space:** Follow `docs/SPACE-DESIGN.md` and the temporary reference screenshots (`pokedex-reference.png`, `evolutions-reference.png`, `evolutions-forms-reference.png`). Bundle verified official form images **inside the Space** (never hotlink, never emoji placeholders).
5. **Screenshot audit:** Inspect the Space visually to verify the hero avatar and **every evolution card image render cleanly (0 broken images)**.
6. **Save tiny profile:** Store `update_source` (captured from the install origin URL; **if unknown, ask the user where the skill came from** — never hardcode a repo name in skill instructions) and the pinned `version`.
7. **Clean up temp files last:** Only **after** the Space passes audit and the profile is saved, delete any local CSV copy, temporary reference screenshot copies, and `.git`. Long-term keep **`SKILL.md`, `skill.yaml`, `docs/`, and profile only**.

## Safe Self-Updates (Scheduled Update-Check Role)

- Add an explicit **update-check role** to the scheduled task (run once a week during the weekly check, or on either of the twice-a-week checks, plus on user request).
- Check the latest commit/version at `update_source` (GitHub host link: `https://github.com/jithujsam/pokemon-growth-muse-skill`).
- If a newer version exists:
  1. Show a clear **update log** first: **version/commit, what changed, what added, what removed, risks, and files changed**.
  2. Back up the current skill text and internal profile before updating.
  3. **Text skill files:** Auto-update only the text skill files (`SKILL.md`, `skill.yaml`, `docs/`) after showing the update log, verify the tracker still works afterwards, and **rollback immediately** if anything breaks.
  4. **Space design changes:** If there are any changes to the **Space** (`docs/SPACE-DESIGN.md` or UI layout), tell the user clearly: *"There is an update in the Pokédex Space design — do you want to update it?"*
  5. **Never** change profile values, avatar, evolution, schedule, or Space layout without explicit user approval.
  6. Record update history internally.

## Details

- Space layout & screenshot audit: `docs/SPACE-DESIGN.md`
- Growth bars, curve, usage bonus & anti-farming: `docs/XP-FRIENDSHIP.md`
- Official evolutions, forms, GBA prompts & sub-levels: `docs/EVOLUTION.md`
- Optional shiny, frames, habitats & meaningful accessories: `docs/COSMETICS.md`

---

*Fan-made, Pokémon-inspired skill for Meta Muse. Not affiliated with Meta, Nintendo, Game Freak, Creatures Inc., or The Pokémon Company. The author is not responsible for Meta tool outputs or policy.*
