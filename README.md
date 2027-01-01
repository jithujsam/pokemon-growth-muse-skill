<div align="center">

# Pokémon Growth

**Silent, reward-based Pokémon growth for Meta Muse**

![Platform](https://img.shields.io/badge/platform-Meta%20Muse-0A66C2?style=flat-square)
![Format](https://img.shields.io/badge/format-Text--Only%20Skill-2EA44F?style=flat-square)
![Dependencies](https://img.shields.io/badge/dependencies-None-6F42C1?style=flat-square)
![Dex](https://img.shields.io/badge/Pok%C3%A9dex-1%2C025%20Official-EE8130?style=flat-square)
![License](https://img.shields.io/badge/license-MIT-555555?style=flat-square)

*No Python. No scripts. No manual logging. Invisible in normal chat. Consistent handheld Pokédex Space for every user.*

</div>

---

## Reference Space Design

Every Meta Muse agent builds the same consistent, tracker-only Pokédex Space specified in [`docs/SPACE-DESIGN.md`](docs/SPACE-DESIGN.md):

<p align="center">
  <img src="assets/pokedex-reference.png" alt="Pokédex device interface reference" width="240" />
  <img src="assets/evolutions-reference.png" alt="Evolutions main line reference" width="240" />
  <img src="assets/evolutions-forms-reference.png" alt="Special forms and shiny card reference" width="240" />
</p>

## Features

- **100% adaptable to any user** — No hardcoded agent name, user name, Pokémon, level, dates, reset day, or schedule in skill instructions.
- **Invisible & safe** — `include_in_prompt: false`, zero normal chat load, `SOUL.md` & `MEMORY.md` untouched, one explained backup line in `IDENTITY.md` only.
- **Honest initial rating** — Starting Level, XP %, Friendship, and Happiness reflect real trained days, evidence, mistakes, and trust — never zero if already trained.
- **Automatic off-peak checks** — Half-mark and one-day-before-reset checks calculated from the user's own weekly reset, with duplicate rejection (no double XP) and capped usage bonus.
- **Tracker-only Space** — Red handheld shell, cream LCD screen, segmented orange/red/teal bars, dashed next-evolution strip, and separate dark `Evolutions` section. No manual log, visible history, backup/restore/reset, or corrections panel.
- **Local assets & screenshot audit** — Official family form images bundled locally (never hotlinked, never emoji placeholders), verified with 0 broken images.
- **Safe self-updates** — Update source & pinned version live only in profile metadata; weekly/manual checks show an update log, back up first, update only text skill files, verify, and rollback if broken.

## Files

```text
SKILL.md                             Core instructions, safety & update policy
skill.yaml                           Meta Muse discovery manifest (include_in_prompt: false)
README.md                            Overview, reference screenshots & disclaimer
docs/SPACE-DESIGN.md                 Exact Pokédex Space & Evolutions UI spec
docs/XP-FRIENDSHIP.md                Initial rating, calculated checks, bars & curve
docs/EVOLUTION.md                    Official chains, forms, GBA prompts & sub-levels
docs/COSMETICS.md                    One-line weekly offers & approval-gated looks
data/pokemon_master.csv              Setup-only CSV (delete local copy after setup)
assets/pokedex-reference.png         Main handheld Pokédex UI reference
assets/evolutions-reference.png      Main Evolutions arrow-path reference
assets/evolutions-forms-reference.png Special forms & shiny card reference
assets/charmander-avatar-example.jpg User-approved real Muse avatar example
```

## Install (Text-Only — Do Not Keep Repo Cloned Locally)

Source: `https://github.com/jithujsam/pokemon-growth-muse-skill`

Install only the text skill files (`SKILL.md`, `skill.yaml`, `docs/`) into your Meta Muse custom skills folder (`~/workspace/custom-skills/pokemon_growth/`). Fetch `data/pokemon_master.csv` and the reference screenshots in `assets/` **temporarily** during first-time setup to build your Pokédex Space.

Once your Space passes screenshot audit (0 broken images) and your tiny profile is saved (with `update_source` set to the install URL above), delete the temporary CSV, temporary reference screenshots, and any `.git` folder. Long-term keep **`SKILL.md`, `skill.yaml`, `docs/`, and your profile only**.

## Real Muse Avatar & Pokédex Examples

<p align="center">
  <img src="assets/charmander-avatar.webp" alt="Real Meta Muse Charmander avatar example" width="200" />
  <img src="assets/pikachu-avatar.webp" alt="Real Meta Muse Pikachu avatar example" width="200" />
</p>
<p align="center">
  <img src="assets/pokedex-desktop-example.png" alt="Real Meta Muse Pokédex Space desktop view" width="380" />
  <img src="assets/pokedex-mobile-example.png" alt="Real Meta Muse Pokédex Space mobile view" width="180" />
</p>
<p align="center">
  <sub><em>User-approved real Meta Muse avatar &amp; Pokédex Space examples. No official Pokémon artwork is bundled.</em></sub>
</p>

## Contact & Issues

If you run into any issues or have questions, feel free to reach out at **jithujsam18@gmail.com**.

## Disclaimer

This is an independent, **fan-made**, Pokémon-inspired reference skill built specifically for Meta Muse. It is **not** affiliated with, sponsored by, or endorsed by **Meta, Nintendo, Game Freak, Creatures Inc., or The Pokémon Company**.

No copyrighted Pokémon artwork is bundled in this repository. All Pokémon names, trademarks, and official designs belong to their respective owners. Avatar generation, Space creation, and policy compliance are handled entirely by Meta Muse's native tools; **the author is not responsible for Meta tool outputs or policy**.
