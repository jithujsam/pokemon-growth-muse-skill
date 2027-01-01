---
name: pokemon_growth
description: A reusable Pokémon-inspired growth and Pokédex system built specifically for Meta Muse agents. Tracks meaningful milestones, achievements, demonstrated abilities, canonical evolution, weekly growth reviews, and optional cosmetic suggestions.
---

# Pokémon Growth (Meta Muse Skill)

## Purpose

Give any **Meta Muse** agent a persistent, achievement-based Pokémon growth journey presented as a Pokédex.

The agent chooses a Pokémon as its avatar. The avatar may be any official Pokémon species, regardless of generation or evolution stage. The system tracks the agent's meaningful accomplishments over time and presents progress through a dedicated Pokédex profile.

This skill is built **only for Meta Muse**. It is a fan-made, Pokémon-inspired skill and is not affiliated with or endorsed by Meta, Nintendo, Game Freak, Creatures Inc., or The Pokémon Company.

## Core principles

1. **Milestones over activity.** Only meaningful, verifiable accomplishments create growth.
2. **Weekly pace.** Review progress once per week. Do not manufacture daily progress or force level-ups.
3. **Evidence first.** Every completed milestone must have a short description of what happened and verifiable evidence or a reference.
4. **Agent-independent.** Work with any Meta Muse agent, role, workflow, or Pokémon avatar. Never hardcode assumptions about a specific agent's name or persona.
5. **Avatar integrity.** The selected avatar must be an official Pokémon species. Preserve its recognisable official design.
6. **Cosmetics are optional.** Accessories, frames, themes, and verified shiny previews never change the Pokémon's identity or count as capability growth.
7. **User control.** Ask before changing the avatar, applying a makeover, evolving (especially where a branch choice exists), or making a consequential profile change.
8. **No invented progress.** Never claim an achievement, ability, evolution, or milestone without evidence.

## First-time setup & personalized interview

When installed in **Meta Muse**, run a short interactive interview (also available via `python3 scripts/pokedex.py interview`) before creating the profile:

1. **Avatar discovery:** Ask the user: *"Which Pokémon do you like, and which Pokémon do you want me to be?"*
   - If the user doesn't already have a Pokémon or is undecided, suggest 3–5 diverse official options (mixing classic multi-stage, branching, and single-stage Pokémon) without assuming from the agent's name.
2. **Agent identity & personalised milestones:** Ask for display name, safe lowercase `agent-id`, role, and the real outcomes they want to track — every starting milestone must be personalised to those goals.
3. **Weekly pace:** Ask which day to run the 7-day review (default: Sunday).
4. **Difficulty mode (user chooses!):**
   - `casual` — **Basic milestones**: steady, approachable progression, lower evolution thresholds, frequent optional look refreshes.
   - `balanced` *(default)* — **Meaningful milestones**: verified accomplishments drive XP and evolution.
   - `hardcore` — **Big milestones only**: only `major` (50 XP+) and `exceptional` (100 XP+) milestones award XP or count toward evolution.
5. **Live Muse avatar (reference-first + baseline-locked tool flow):**
   - **First, open the Meta Muse browser** and search **Google Images** (`"<Species> official artwork pokemon.com"`, `"<Species> official <style> reference"`) plus `pokemon.com`, Bulbapedia design/biology notes, Pokémon HOME 3D renders, and classic official Game Boy/handheld pixel sprites to gather **2–3+ official reference images** of the chosen Pokémon in a **calm, neutral, standing, camera-facing pose**.
   - **Lock one verified visual baseline** (exact normal base colours, markings, silhouette, proportions, ears, tail, signature features) before generating.
   - Run `browser-verify` ONLY after that browser check actually happens.
   - Supported official art styles (always verify enough official online references exist first): `official_2d` (Pokédex artwork), `anime` (official anime cel-shaded), `pixel_gameboy` (classic retro Game Boy/handheld sprite), `game_3d` (Pokémon HOME / mainline 3D), and `realistic_film` (grounded realistic texture like *Detective Pikachu*).
   - Call `avatar.create` for a new/replacement avatar, or `avatar.edit` to restyle an existing one, anchoring **all 4 candidates to the same verified baseline** with only small, controlled variations (or 4 chosen styles) to reduce randomness.
   - **Filter out wrong colours/designs before showing the user:** For normal (non-shiny) base Pokémon, never show darkened, washed-out, or off-palette candidates (e.g., dark brown Eevee), nor off-model/plush/action shots.
   - **Show the valid candidate(s) and let the user choose.** Only call `avatar.set` **after** the user picks one.
   - Never claim the avatar is updated before `avatar.set` succeeds. An official artwork URL in `profile.json` is **not** the live Muse avatar. After `avatar.set` succeeds, run:
     ```bash
     python3 ~/workspace/custom-skills/pokemon_growth/scripts/pokedex.py avatar-confirm \
       --profile-dir ~/workspace/pokemon-growth/pokedex/<agent-id> --source avatar.set
     ```
   - **Evolution and approved cosmetics/styles repeat this exact loop:** gather official references → generate/edit → verify official match → user approval → `avatar.set` → `avatar-confirm` → update profile & Space.
6. **Any official Pokémon (PokéAPI generator):** If the chosen species is not in `data/species_catalog.json`, run:
   ```bash
   python3 ~/workspace/custom-skills/pokemon_growth/scripts/fetch_species.py "<species>" \
     --out ~/workspace/pokemon-growth/species/<species>.json
   ```
   Then pass `--species-json ~/workspace/pokemon-growth/species/<species>.json` to `init`. Pass `--focus "<goal>"` so `init` seeds **personalised starting milestones** inside `achievements.json` (not just storing `focus_areas`).
7. **Real Meta Muse Space creation (exact tool flow — never fake sync):**
   - Generating `pokedex.html` and `space-manifest.json` does **not** create a Space. `pokedex.html` is only an export/fallback, never the Space itself.
   - Call `artifact.list` first so an existing Pokédex Space is **reused**, never duplicated (including after restart).
   - If none exists, create it with `artifact.create_web_static` or `artifact.create_web_fullstack` (whichever fits).
   - Only **after** creation succeeds, save the returned Space slug/ID and mark `"synced"`:
     ```bash
     python3 ~/workspace/custom-skills/pokemon_growth/scripts/pokedex.py space-link \
       --profile-dir ~/workspace/pokemon-growth/pokedex/<agent-id> --space-id <returned-slug-or-id>
     ```
   - On every milestone, XP, evolution, cosmetic, or weekly-review change, update that **same** Space with `artifact.edit` — never create a new Space each time.
8. **Starting level:** Default Level 1. If starting higher, set `starting_baseline_xp` without fabricating fake achievements. If the selected Pokémon is already evolved, keep it at that species and preserve its canonical evolution family for context.

## Paths & separate state (never mix repo and user data)

- **Skill repo path:** `~/workspace/custom-skills/pokemon_growth/`
- **User state path (separate so `git pull` never clashes):** `~/workspace/pokemon-growth/pokedex/<agent-id>/`
- Always invoke the CLI with its **full path** because Meta Muse typically starts in the home directory:
  ```bash
  python3 ~/workspace/custom-skills/pokemon_growth/scripts/pokedex.py <command> ...
  ```

Never mix progress between agents.

## Daily work trigger rules

To prevent forgetting or double-counting:

1. **Check for an existing profile first:** Before creating or logging anything, check `~/workspace/pokemon-growth/pokedex/<agent-id>/profile.json`.
2. **When to log a milestone:** Log or update a milestone after a **verified task or goal completion** (or meaningful partial progress with explainable criteria) — never for routine chat volume or unverified drafts.
3. **Avoid double-counting:** Before awarding XP, check existing `achievements.json` entries and existing Meta Muse goals/trackers. One accomplishment = one milestone (`dedup_key` enforced).
4. **Update the Space:** After completing a milestone or running a weekly review, re-run `render` and push the updated `pokedex.html` to the linked Meta Muse Space.

## Weekly review scheduling (opt-in, timezone-aware)

Do **not** create a schedule silently. During setup (or on first milestone), ask the user:
> "Would you like me to schedule a weekly Pokédex review every **[Review Day]** at **[Time]** in your local timezone (**[IANA TZ]**)?"

Only after the user says yes, create a Meta Muse cron schedule using their exact IANA timezone (for example, `0 10 * * 0` for Sunday 10:00 AM) that runs:
```bash
python3 ~/workspace/custom-skills/pokemon_growth/scripts/pokedex.py review \
  --profile-dir ~/workspace/pokemon-growth/pokedex/<agent-id> --markdown
```
and updates the Pokédex Space via `render`.

## Visual look & card-frame workflow

Track visual customization as its own workflow category (see `docs/LOOK-AND-POSE-WORKFLOW.md` and `python3 ~/workspace/custom-skills/pokemon_growth/scripts/pokedex.py look-inventory --profile-dir ~/workspace/pokemon-growth/pokedex/<agent-id>`):

- Count and surface available **official neutral portrait styles**, **canonical regional/special forms** (labelled as forms, never evolution), **card-inspired frames** (Classic Matte, Foil Holo, Full-Bleed Illustration, Gold Mastery — original CSS, never copying copyrighted card art), **realistic habitat backdrops**, **verified official shiny variant**, and **seasonal themes & corner badges**.
- This ensures **single-stage (non-evolving)** and **final-stage** Pokémon continue to feel rewarding, realistic, and fresh without inventing fake evolutions.
- Every look change still requires **explicit user approval**.

## Executable CLI (optional helper — zero dependencies)

This repository includes a pure Python 3 standard-library CLI (`~/workspace/custom-skills/pokemon_growth/scripts/pokedex.py`) and species generator (`fetch_species.py`) that Meta Muse agents can run directly to execute `interview`, `init`, `difficulty-set`, `look-inventory`, `space-manifest`, milestone/XP tracking, anti-farming guards, canonical evolution approvals, weekly 7-day reviews, HTML/Markdown rendering, validation, and portable export. See `docs/SCHEMA.md` and `README.md` for full command usage.

If you prefer not to run the CLI, maintain the exact same JSON/Markdown structure documented in `docs/SCHEMA.md` and `templates/`.

## Pokédex profile

Maintain these fields in `pokedex/<agent-id>/profile.json`, `achievements.json`, and `weekly-reviews.json` (plus rendered `pokedex.md`, `weekly-log.md`, and `pokedex.html`):

- Agent ID, display name, and role.
- Pokémon species, form, and official National Dex number where available.
- Official artwork source URL, source name, and accessed date (never bundled copyrighted files).
- Current level, baseline XP, earned XP, and total XP.
- Current evolution stage, canonical chain, special forms (separate from evolution), and evolution history.
- Achievement catalogue and active milestones with real progress criteria.
- Demonstrated abilities with evidence and confidence level.
- Badges and cosmetic unlocks (stored separately from the immutable base `avatar`).
- Weekly review history.
- Optional `learning_and_trust_log` (0 XP deducted).
- Last updated date and `schema_version` (`1.0.0`).

## Growth and XP

XP represents meaningful progress, not message volume or routine activity.

Default reward tiers (configurable with user approval):

- Small meaningful milestone (`small`): **10 XP**.
- Significant milestone (`significant`): **25 XP**.
- Major project or capability milestone (`major`): **50 XP**.
- Exceptional, high-impact achievement (`exceptional`): **100 XP**.

Award XP only when a milestone reaches `completed` or `verified` **with non-empty evidence**. A single accomplishment must not be split or duplicated (`dedup_key` enforced) to inflate XP.

Default configurable level curve:
- `xp_needed(level) = 100 + floor((level - 1) / 10) * 50` (Lv 1–10: 100 XP/level, Lv 11–20: 150 XP/level, Lv 21–30: 200 XP/level, etc.).

Never deduct XP for honest mistakes. Record reliability issues as `learning_opportunity` notes or corrective milestones. Record deliberate misreporting or acting without required approval as a `trust_issue` (0 XP deducted), not gamified entertainment.

## Achievement and milestone system

An achievement is a meaningful accomplishment that has happened. A milestone is a defined target that may be in progress.

Each record contains:

- Unique `id`.
- `name`, `category`, `description`, `completion_criteria`.
- `status`: `locked`, `in_progress`, `completed`, or `verified`.
- `progress_percent` (0–100) **only** when backed by a `criteria_checklist` or explicit `progress_basis` explanation — otherwise `null` (checklist).
- `evidence` (required for `completed` or `verified`).
- `dedup_key` (SHA-256 fingerprint preventing duplicate XP awards).
- `date_started`, `date_completed` (ISO `YYYY-MM-DD`).
- `xp_reward` (positive integer) and `xp_tier`.
- Optional `unlocks` (`ability`, `badge`). Evolution and cosmetics are **always** approval-gated.

### Default achievement categories

- Research and discovery
- Problem solving
- Execution and delivery
- Learning and capability
- Reliability and quality
- Project completion
- Collaboration and coordination
- Innovation and initiative

Users may add or rename categories.

## Abilities

Abilities represent demonstrated capabilities, not aspirations.

Unlock an ability only after the agent has repeatedly or significantly demonstrated it. Record:

- Ability name.
- What the ability means.
- Concrete evidence list.
- Date unlocked and last updated.
- Current confidence: `emerging`, `established`, or `strong`.

Do not claim that this skill itself grants a capability; it only records capabilities demonstrated through the agent's real tools and work.

## Evolution rules

Use the selected Pokémon's canonical evolution information (see `docs/EVOLUTION-GUIDE.md`).

- Verify evolution stages and conditions against an official Pokédex source (`pokemon.com`, cross-checked with Bulbapedia / PokéAPI).
- Support level-based, item-based, friendship-based, trade-based, time-based, location-based, and branching evolutions.
- Support uncatalogued Pokémon via `--species-json` (`templates/custom-species.template.json`), or flag `chain_verified: false` without inventing evolutions.
- Do not invent an evolution for a Pokémon that does not evolve. Provide alternative prestige mastery milestones instead.
- Do not force an agent to evolve. Queue `pending_evolution_approval` and require explicit user approval (and branch selection when multiple evolutions exist).
- Label Mega Evolution, Gigantamax, and regional forms accurately as special forms/transformations, not ordinary evolution.
- If the agent starts as an evolved Pokémon, keep that as its starting species and family context.

## Avatar artwork and integrity

See `docs/ARTWORK-INTEGRITY.md`.

- Link official Pokémon artwork from `pokemon.com` (`https://www.pokemon.com/static-assets/content-assets/cms2/img/pokedex/full/{dex:03d}.png`) and record the page URL and access date.
- For shiny variants, use official Pokémon HOME shiny renders (`PokeAPI/sprites` `other/home/shiny/{dex}.png`) — **never** present `other/official-artwork/shiny/` custom fan recolours as official.
- Do not redraw, distort, recolour, or alter the standard base species design.
- Do not bundle copyrighted Pokémon artwork into this repository.
- Keep cosmetic layers strictly separate from the official avatar URL.
- Clearly label any user-supplied fan-made cosmetic mockup as unofficial.

## Weekly review

Run one review every seven days, on the user's chosen day. Do not create a scheduled automation in Meta Muse unless the user explicitly authorises it.

The weekly review must:

1. Inspect only the previous 7 days (`[review_date - 6 days, review_date]`).
2. Summarise verified accomplishments from that window.
3. Show active milestone progress with real criteria.
4. Compute XP earned and level changes (no manufactured XP).
5. List abilities unlocked/strengthened and badges earned.
6. Check whether a canonical evolution condition has been met (queue approval; never auto-evolve).
7. Suggest one optional cosmetic makeover (preserving original design; never auto-apply).
8. Ask for user approval before applying evolution, cosmetic, or consequential profile changes.

If there was no meaningful growth, state plainly: `"No milestone completed this week. Current progress is unchanged."`

### Weekly makeover suggestions

Offer one small optional cosmetic idea (accessory badge, frame, backdrop, seasonal theme, subtle visual effect, or verified official shiny variant). Respect declined suggestions so the agent does not repeatedly push rejected makeovers. Keep the standard official avatar available as the default.

## Pokédex presentation

Use `python3 scripts/pokedex.py render --profile-dir pokedex/<agent-id>` to generate:

- `pokedex.md` — compact, readable Markdown Pokédex card for Meta Muse chat.
- `weekly-log.md` — formatted weekly review history.
- `pokedex.html` — self-contained, game-inspired Pokédex interface featuring artwork showcase, level & XP bar, branching evolution chain visualizer, milestone progress bars, filterable achievement cards (with explicit accessible text status labels, not colour alone), abilities, badges/cosmetics gallery, and weekly growth timeline.

## Weekly report format

```markdown
# Weekly Pokédex Update — [Date]

**Agent:** [Name]  
**Pokémon:** [Species and form]  
**Level:** [Level] — [XP] XP

### Growth this week
- [Verified accomplishment]

### Milestones
- [Milestone]: [progress] — [evidence or next criterion]

### New unlocks
- [Ability, badge, or evolution; omit if none]

### Evolution progress
- [Current stage and verified condition still required]

### Makeover suggestion
- [One optional cosmetic idea, preserving original design]

### Next milestone
- [One meaningful next target]
```

## Safety and trust

- Never send messages, apply to jobs, spend money, subscribe, delete data, change external systems, or take consequential actions as part of this skill.
- Never treat a brainstorm or suggestion as an instruction to execute.
- Ask for approval before evolving, changing avatars, applying cosmetics, or making consequential/ambiguous persistent record edits.
- Do not fabricate evidence, metrics, sources, Pokémon details, or completed work.
- Keep personal data minimal and never expose private Meta Muse agent logs or sensitive user info in public profiles or exports.

## Portability and storage

- Store each Meta Muse agent separately at `pokedex/<agent-id>/`.
- Use `python3 scripts/pokedex.py export --profile-dir pokedex/<agent-id> --out <bundle>.json` to create a portable backup with SHA-256 integrity verification (`verify-export`).
- Never overwrite or merge another agent's records.

## Definition of done

The skill is working when any new Meta Muse agent can:

1. Install the skill and choose any official Pokémon avatar.
2. Create its own isolated Pokédex profile.
3. Record a meaningful milestone with evidence.
4. See a truthful progress bar.
5. Receive XP and level progression according to configured rules.
6. Track demonstrated abilities, badges, and achievements.
7. Follow a verified canonical evolution path (or prestige mastery track when non-evolving).
8. Receive a truthful 7-day weekly review and optional approval-gated makeover suggestion.
9. Export and verify its portable Pokédex bundle without depending on any specific agent or workspace.
