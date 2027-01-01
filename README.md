# Pokémon Growth (Meta Muse Skill)

A lightweight, **text-only**, reward-based Pokémon growth system for **Meta Muse**.

No Python code, no dependencies, no daily bookkeeping, and invisible in normal chat. Your Meta Muse builds its own lightweight tracker, optional Space Pokédex, and live avatar using its native tools.

## Files

- `SKILL.md` — Core instructions, invisibility rules, setup, and native Muse flow
- `skill.yaml` — Muse discovery manifest (`include_in_prompt: false`)
- `docs/XP-FRIENDSHIP.md` — XP curve (Lv 1–100), friendship/happiness bars, difficulty modes, anti-farming
- `docs/EVOLUTION.md` — Official evolutions, GBA-style ask/stop logic, browser research, Mega sub-levels
- `docs/COSMETICS.md` — Optional shiny, frames, habitats, and meaningful accessories
- `data/pokemon_master.csv` — Kept on GitHub only; Muse fetches just the selected Pokémon row and deletes any temp copy

## Install

```bash
git clone https://github.com/jithujsam/pokemon-growth-muse-skill.git ~/workspace/custom-skills/pokemon_growth
```

Update anytime with:

```bash
git -C ~/workspace/custom-skills/pokemon_growth pull
```

## Licence & Notice

Fan-made, Pokémon-inspired skill built only for Meta Muse. Not affiliated with or endorsed by Meta, Nintendo, Game Freak, Creatures Inc., or The Pokémon Company. No copyrighted Pokémon artwork is bundled.
