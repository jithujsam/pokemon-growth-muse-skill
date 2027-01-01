# Evolution Guide

Pokémon Growth models canonical Pokémon evolution chains alongside meaningful agent growth.

## Supported Evolution Patterns

| Pattern | Example | How Pokémon Growth Handles It |
| --- | --- | --- |
| **Linear level-based** | Charmander → Charmeleon → Charizard | Tracks verified canonical levels (Lv 16, Lv 36) plus evidence-backed milestone gates. |
| **Friendship-based** | Pichu → Pikachu | Represents canonical high friendship as sustained verified collaboration history (never pretending the AI performed a game mechanic). |
| **Item-based & regional branch** | Pikachu → Raichu / Alolan Raichu | Surfaces both canonical branches (`Thunder Stone` / `Thunder Stone in Alola`) and requires explicit user choice & approval. |
| **Multi-branch evolution** | Eevee → Vaporeon / Jolteon / Flareon / Espeon / Umbreon / Leafeon / Glaceon / Sylveon | Renders every canonical branch; supports item, friendship+time, friendship+move, and location conditions. User chooses the branch. |
| **Trade-based** | Kadabra → Alakazam (via custom verified species JSON) | Represented as a thematic cross-agent handoff or collaboration milestone; never fabricated. |
| **Already-evolved start** | Agent starts as Charizard or Raichu | Keeps the chosen species at its canonical stage and preserves the family chain for context — never forces a reset to Stage 1. |
| **Non-evolving (single-stage)** | Lapras | Sets `can_evolve: false`. Never invents a fake evolution. Offers **prestige mastery milestones** (ribbons, crests, badges) instead. |
| **Special forms** | Mega Charizard X/Y, Gigantamax Pikachu, Mega Raichu X/Y | Stored in `special_forms[]` and labelled as temporary transformations/forms — **never** ordinary evolution. |
| **Uncatalogued species** | Any Pokémon not in `data/species_catalog.json` | Accepts user-provided verified JSON (`--species-json`, see `templates/custom-species.template.json`), or creates an honest stub with `chain_verified: false` until verified against an official Pokédex source. |

## Approval Rule

Evolution is **never automatic**. When `evolution-check` (or the weekly review) detects eligibility:

1. A pending request is written to `profile.json -> evolution.pending_evolution_approval`.
2. The Meta Muse agent asks the user for explicit approval (and branch selection when multiple canonical evolutions exist).
3. Only after approval is `evolution-approve --target <slug> --approved-by <user>` executed, recording the event in `evolution.history` while preserving all XP, achievements, abilities, badges, and weekly logs.

## Using Any Pokémon Outside the Offline Catalog

Copy `templates/custom-species.template.json`, verify every field against `pokemon.com` and Bulbapedia (including `accessed_date`), and pass it when initialising:

```bash
python3 scripts/pokedex.py init \
  --root pokedex \
  --agent-id my-agent \
  --name "My Agent" \
  --species "Gardevoir" \
  --species-json path/to/verified-gardevoir.json \
  --render
```
