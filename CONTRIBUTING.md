# Contributing to Pokémon Growth (Meta Muse Skill)

Thanks for helping improve **Pokémon Growth** for Meta Muse!

## Ground Rules

1. **Meta Muse focus.** Keep instructions, workflows, and terminology tailored to Meta Muse.
2. **Agent independence.** Never add hardcoded references to private or personal agents, logs, or user data.
3. **Zero external dependencies.** Core scripts in `scripts/` must remain pure Python 3 standard library.
4. **Canonical Pokémon accuracy.** Every species addition to `data/species_catalog.json` must be verified against official Pokémon references (`pokemon.com`, cross-checked with Bulbapedia / PokéAPI) and include `accessed_date`. Never invent evolutions or shiny colours.
5. **No copyrighted assets.** Do **not** commit Pokémon artwork PNGs, sprites, or custom fan-recoloured art labelled as official. Link official `pokemon.com` artwork and Pokémon HOME shiny renders (`PokeAPI/sprites` `other/home/shiny/`) only.
6. **Meaningful tests.** Run the full test suite before opening a PR:

```bash
python3 -m unittest discover -s tests -v
```

## Adding a Species to `data/species_catalog.json`

1. Verify National Dex number, types, category, canonical abilities, evolution stages, triggers, and special forms (Mega/Gigantamax/Regional kept under `special_forms`).
2. Verify `official_page_url` and `official_artwork_url` on `pokemon.com`.
3. Verify the official shiny palette and `other/home/shiny/<dex>.png` link (never `other/official-artwork/shiny/`).
4. Add unit test assertions if introducing a new evolution pattern.

## Pull Request Checklist

- [ ] No hardcoded agent names or private user data
- [ ] Zero third-party Python dependencies added
- [ ] No copyrighted artwork bundled
- [ ] `python3 -m unittest discover -s tests -v` passes
- [ ] Example profiles pass `pokedex.py validate`
