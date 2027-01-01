# Pokémon Growth — Universal Meta Muse Skill

A reusable, Pokémon-inspired progression and Pokédex skill built **only for Meta Muse** agents.

Give any Meta Muse agent — regardless of role, personality, name, or Pokémon species — an independent, evidence-first Pokédex where it tracks real accomplishments, milestone progress bars, demonstrated abilities, badges, canonical evolution, honest weekly reviews, and optional cosmetic makeovers.

> **Disclaimer:** This is a fan-made, Pokémon-inspired skill built specifically for Meta Muse. It is **not** affiliated with, sponsored by, or endorsed by Meta, Nintendo, Game Freak, Creatures Inc., or The Pokémon Company. Pokémon names, species designs, and official artwork belong to their respective owners. **No copyrighted Pokémon artwork is bundled in this repository.**

## Features

- **Avatar discovery & neutral standing pose rubric** — Asks *"Which Pokémon do you like, and which Pokémon do you want me to be?"* (suggests options if undecided) and uses the Meta Muse browser to pick calm, standing, camera-facing official portraits — never mid-move or action shots.
- **Automatic Meta Muse Space Pokédex** — Scaffolds a self-contained Pokédex web app (`pokedex.html` + `space-manifest.json`) ready to launch as a **Meta Muse Space** on install.
- **Personalised interview & difficulty modes** — Choose `casual` (basic milestones), `balanced` (default), or `hardcore` (big milestones only) to tailor XP eligibility and evolution thresholds.
- **Visual Look & Card-Frame Workflow** — Tracks neutral official portrait styles, canonical forms, card-inspired frames (Matte, Holo, Illustration, Gold Mastery), realistic habitat backdrops, seasonal themes, and verified official shiny variants — keeping even single-stage (non-evolving) Pokémon fresh and rewarding.
- **Independent Pokédex profiles** — One isolated `pokedex/<agent-id>/` directory per Meta Muse agent. Zero hardcoded agent names or assumptions.
- **Any official Pokémon** — Supports linear chains (Charmander), friendship & regional branches (Pikachu → Raichu / Alolan Raichu), multi-branch chains (Eevee), already-evolved starts (Charizard), non-evolving Pokémon (Lapras), and custom verified species JSON.
- **Evidence-first XP & anti-farming** — XP is awarded only on completed/verified accomplishments with evidence. Duplicate `dedup_key` fingerprints, zero/negative XP, and arbitrary percentages are rejected.
- **Approval-gated evolution & cosmetics** — Evolution and optional makeovers always require explicit user approval.
- **Honest 7-day weekly reviews** — Summarises only the past seven days. If nothing meaningful happened, says so plainly without manufacturing XP.
- **Portable exports & zero dependencies** — SHA-256 verified JSON export bundle (`export` / `verify-export`), running purely on Python 3 standard library.

## Installation (Meta Muse)

1. Copy or clone this repository into your Meta Muse workspace skills directory (for example, `skills/pokemon-growth/`).
2. Confirm `python3 --version` (Python 3.10+ recommended; zero `pip install` needed).
3. Load `SKILL.md` in Meta Muse and run first-time setup with your agent:
   - Choose your agent display name and safe lowercase `agent-id`.
   - Choose any official Pokémon species (and optional form).
   - Pick your starting level (default: `1`).
   - Pick your weekly review day (default: `Sunday`).
4. Only authorise a recurring 7-day Meta Muse schedule if you want automatic weekly review prompts.

## Quick Start

```bash
# 1. Inspect the verified offline species catalog
python3 scripts/pokedex.py list-species

# 2. Initialise a new agent Pokédex (e.g., Charmander)
python3 scripts/pokedex.py init \
  --root pokedex \
  --agent-id ember \
  --name "Ember" \
  --species "Charmander" \
  --role "Research Assistant" \
  --render

# 3. Track an active milestone with explainable partial progress
python3 scripts/pokedex.py milestone-add \
  --profile-dir pokedex/ember \
  --id ms-lit-review \
  --name "Complete Quarterly Literature Synthesis" \
  --category "Research and discovery" \
  --description "Synthesise verified primary sources into a structured briefing." \
  --criteria "10 primary sources verified with citations and executive summary." \
  --xp major \
  --status in_progress \
  --progress 40 \
  --progress-basis "4 of 10 sources verified."

# 4. Complete a milestone with verifiable evidence (awards XP)
python3 scripts/pokedex.py milestone-complete \
  --profile-dir pokedex/ember \
  --id ms-lit-review \
  --evidence "Briefing saved at briefs/q1-synthesis.md with 10 cited primary sources."

# 5. Run a truthful 7-day weekly review
python3 scripts/pokedex.py review --profile-dir pokedex/ember --markdown

# 6. Validate integrity & render Markdown + game-style HTML Pokédex
python3 scripts/pokedex.py validate --profile-dir pokedex/ember
python3 scripts/pokedex.py render --profile-dir pokedex/ember

# 7. Export a portable backup bundle & verify checksum
python3 scripts/pokedex.py export --profile-dir pokedex/ember --out ember-export.json
python3 scripts/pokedex.py verify-export --bundle ember-export.json
```

### Evolution & Cosmetic Approval Flow

```bash
# Check evolution eligibility (never auto-evolves)
python3 scripts/pokedex.py evolution-check --profile-dir pokedex/ember

# Queue and explicitly approve evolution when eligible
python3 scripts/pokedex.py evolution-request --profile-dir pokedex/ember
python3 scripts/pokedex.py evolution-approve --profile-dir pokedex/ember \
  --target charmeleon --approved-by "Trainer Name"

# Suggest an optional official shiny makeover (never auto-applies)
python3 scripts/pokedex.py cosmetic-suggest --profile-dir pokedex/ember --prefer cos-official-shiny
python3 scripts/pokedex.py cosmetic-decide --profile-dir pokedex/ember \
  --id cos-official-shiny --decision approved --by "Trainer Name"
```

## Example Profiles

Two completely generic example profiles ship in `examples/`:

- [`examples/ember-charmander/`](examples/ember-charmander/) — **Ember**, a Charmander research assistant starting from Stage 1 with partial and verified milestones, demonstrated abilities, and a pending optional shiny preview suggestion.
- [`examples/spark-pikachu/`](examples/spark-pikachu/) — **Spark**, a Pikachu automation agent demonstrating a Stage 2 starting species, branching Raichu / Alolan Raichu evolution awareness, badges, and a truthful quiet weekly review.

Open either `pokedex.html` in a browser to see the rendered Pokédex interface.

## Documentation

- [`SKILL.md`](SKILL.md) — Meta Muse skill instructions (source of truth)
- [`docs/META-MUSE-SPACE.md`](docs/META-MUSE-SPACE.md) — Automatic Meta Muse Space Pokédex web app setup & sync
- [`docs/LOOK-AND-POSE-WORKFLOW.md`](docs/LOOK-AND-POSE-WORKFLOW.md) — Calm standing pose rubric, browser search & card-inspired look workflow
- [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) — Architecture, `SKILL.md` review notes, and improvements
- [`docs/SCHEMA.md`](docs/SCHEMA.md) — Complete JSON schema specification
- [`docs/ARTWORK-INTEGRITY.md`](docs/ARTWORK-INTEGRITY.md) — Official artwork & shiny verification rules
- [`docs/EVOLUTION-GUIDE.md`](docs/EVOLUTION-GUIDE.md) — Canonical evolutions, branching, evolved starts, non-evolving mastery & custom species
- [`CONTRIBUTING.md`](CONTRIBUTING.md) — Contribution rules & checklist

### Extra v1.1.0 Commands

```bash
# View onboarding interview prompts (asks Pokémon preference, goals, difficulty & pose style)
python3 scripts/pokedex.py interview

# Inspect all neutral portrait styles, forms, card-inspired frames & backdrops for an agent
python3 scripts/pokedex.py look-inventory --profile-dir pokedex/ember

# Emit Meta Muse Space web app manifest
python3 scripts/pokedex.py space-manifest --profile-dir pokedex/ember

# Change progression difficulty (requires explicit user approval)
python3 scripts/pokedex.py difficulty-set --profile-dir pokedex/ember \
  --mode hardcore --approved-by "Trainer Name"
```

## Running Tests

```bash
python3 -m unittest discover -s tests -v
```

## Licence

MIT Licence for the code, templates, schemas, and documentation — see [`LICENSE`](LICENSE). All Pokémon names, trademarks, species designs, and official artwork remain the property of Nintendo, Game Freak, Creatures Inc., and The Pokémon Company. Meta Muse is a trademark of Meta.
