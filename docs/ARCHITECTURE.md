# Architecture & Specification Review (Meta Muse)

This document explains how **Pokémon Growth** is built specifically for **Meta Muse**, including the review of the originally supplied `SKILL.md` specification and the improvements made without changing the core product direction.

## Target Platform

Pokémon Growth is built **only for Meta Muse**. Every agent on Meta Muse maintains its own isolated Pokédex profile directory inside the Muse workspace (for example, `pokedex/<agent-id>/`), using Meta Muse's normal conversational approval flow and optional user-authorised weekly schedule.

## Review of the Supplied `SKILL.md`

The supplied `SKILL.md` established a strong product foundation:
- Milestones over activity volume, weekly review cadence, evidence first
- Agent-independent Pokédex supporting any official Pokémon species
- Strict user approval before evolving, changing avatars, or applying cosmetics
- Official artwork integrity with no bundled copyrighted assets
- Non-evolving Pokémon mastery alternatives and separation of special forms (Mega/Gigantamax/Regional) from ordinary evolution

### Gaps Identified & Improvements Implemented

| Area | Gap in Original Spec | Improvement Added |
| --- | --- | --- |
| **Schema & versioning** | Suggested `profile.yaml` / `achievements.yaml` filenames without formal fields or `schema_version`. | Formalized versioned schema (`1.0.0`) documented in `docs/SCHEMA.md` and validated by `pokedex.py validate`. |
| **Storage format** | YAML parsing requires third-party packages (`PyYAML`) in Python. | Switched canonical machine-validated storage to **JSON** (`profile.json`, `achievements.json`, `weekly-reviews.json`) — 100% Python stdlib, zero dependencies, valid YAML 1.2 — paired with rendered **Markdown** (`pokedex.md`, `weekly-log.md`) and **HTML** (`pokedex.html`). |
| **XP & level curve** | Said "100 XP per level, gradual increase every ten levels" without exact math. | Deterministic configurable formula: `100 + floor((level - 1) / 10) * 50` (Lv 1–10: 100 XP, Lv 11–20: 150 XP, Lv 21–30: 200 XP). Custom starting levels set `starting_baseline_xp` without fabricating fake achievements. |
| **Anti-XP-farming** | Prohibited splitting accomplishments without enforcement. | Added `dedup_key` (SHA-256 fingerprint of normalized title + evidence), non-empty evidence requirement on completion/verification, positive-integer XP checks, and mandatory `progress_basis` or checklist criteria for numeric progress bars. |
| **Approval state machine** | Required user approval without tracking pending/declined states. | Added explicit `pending_evolution_approval` and `cosmetics.pending_suggestions` queues plus `cosmetics.history` so declined suggestions are respected rather than spammed. |
| **Cosmetic separation** | Required cosmetics to stay separate from base species artwork. | Stored immutable official `avatar` metadata separately from `cosmetics.active`. Shiny variants require `is_official_shiny: true` and a verified official Pokémon HOME reference URL. |
| **Weekly review diffing** | No structured history for 7-day window calculations. | Added `weekly-reviews.json` alongside rendered `weekly-log.md` so each review computes exact 7-day deltas (`[date - 6d, date]`) and emits `"No milestone completed this week. Current progress is unchanged."` when idle. |
| **Learning & trust log** | Mentioned zero XP deduction for mistakes/trust issues without a place to log them. | Added `learning_and_trust_log` with `xp_deducted: 0`. |
| **Visual Pokédex** | Described layout without a renderer. | Added zero-dependency `scripts/render_views.py` producing a polished, game-inspired self-contained `pokedex.html` with zero bundled copyrighted images. |
| **Portable export** | Mentioned backup/export without a bundle format. | Added `export` and `verify-export` with SHA-256 integrity manifest, explicitly excluding private agent logs and copyrighted assets. |

## Repository Structure

```text
pokemon-growth/
├── SKILL.md                 # Meta Muse skill instructions (source of truth)
├── README.md                # Public overview, installation, quick start
├── LICENSE                  # MIT License + Pokémon/Meta trademark notice
├── CONTRIBUTING.md          # Contribution & artwork integrity rules
├── data/
│   ├── species_catalog.json # Verified offline species catalog
│   └── cosmetic_catalog.json# Optional non-canonical cosmetic items
├── scripts/
│   ├── __init__.py
│   ├── pokedex_core.py      # Core progression, validation, review & export engine
│   ├── render_views.py      # Markdown, weekly log, and game-style HTML renderers
│   └── pokedex.py           # Zero-dependency CLI wrapper
├── templates/               # Blank templates for new Muse agents
├── examples/                # Generic Charmander & Pikachu example profiles
├── docs/                    # Architecture, schema, artwork & evolution guides
└── tests/                   # Automated unittest suite (10+ scenarios)
```

## Design Principles

1. **Zero external dependencies.** Everything runs on Python 3 standard library.
2. **Works with or without the CLI.** Meta Muse agents can call `scripts/pokedex.py` directly or maintain the exact same JSON/Markdown files conversationally.
3. **Complete agent isolation.** Each agent owns `pokedex/<agent-id>/`; identifiers are validated against path traversal and cross-checked across all three JSON files.
4. **No hardcoded agent assumptions.** Nothing in the codebase assumes any specific agent name, role, or species.
