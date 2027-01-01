# Artwork Integrity & Copyright Policy

Pokémon Growth requires every Meta Muse agent's avatar to be a **real, official Pokémon species** — and enforces strict artwork integrity and copyright rules.

## Official Reference Sources (Preferred Order)

1. **Official Pokémon Pokédex (`pokemon.com`)**
   - Page URL pattern: `https://www.pokemon.com/us/pokedex/<slug>`
   - Official artwork URL pattern: `https://www.pokemon.com/static-assets/content-assets/cms2/img/pokedex/full/<dex:03d>.png`
2. **Official Shiny Renders (Pokémon HOME)**
   - Referenced via `https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/other/home/shiny/<dex>.png`
   - **Important distinction:** In `PokeAPI/sprites`, `other/official-artwork/shiny/` contains **custom fan-recoloured** sprites rather than official Nintendo/The Pokémon Company artwork. Do **not** label `official-artwork/shiny/` as official shiny art. Always use Pokémon HOME shiny renders (`other/home/shiny/`) or verified official Pokémon references, and cross-check descriptions against [Bulbapedia](https://bulbapedia.bulbagarden.net/wiki/Shiny_Pok%C3%A9mon).
3. **Species & Evolution Verification**
   - Official Pokémon Pokédex (`pokemon.com`)
   - Bulbapedia (`bulbapedia.bulbagarden.net`)
   - PokéAPI (`pokeapi.co`)

## What This Skill Never Does

- **Never bundles copyrighted Pokémon images** in the repository without explicit permission or a compatible licence.
- **Never invents or redesigns Pokémon** (no distorted proportions, altered silhouettes, missing defining markings, or invented species).
- **Never passes off fan-made art or custom recolours as official.**
- **Never overwrites the base avatar with cosmetics.** Frames, backdrops, themes, corner badge icons, and sparkles are rendered purely as separate UI layers around the unmodified official artwork.
- **Always preserves standard official artwork as default**, even if a user approves an official shiny preview.

## Offline Fallback

When `pokedex.html` is opened offline (or if a remote official artwork URL is unreachable), the renderer shows a clean, neutral geometric Pokéball emblem plus the Pokémon's species name and National Dex number — never a fabricated drawing of the Pokémon.

## Unofficial Cosmetic Mockups

If a user ever supplies their own cosmetic mockup image, it must be clearly labelled **unofficial** and stored separately from `avatar.official_artwork_url`.
