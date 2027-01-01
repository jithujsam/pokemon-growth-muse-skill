<div align="center">

# Pokémon Growth

**Silent, reward-based Pokémon growth for Meta Muse**

![Platform](https://img.shields.io/badge/platform-Meta%20Muse-0A66C2?style=flat-square)
![Format](https://img.shields.io/badge/format-Text--Only%20Skill-2EA44F?style=flat-square)
![Dependencies](https://img.shields.io/badge/dependencies-None-6F42C1?style=flat-square)
![Dex](https://img.shields.io/badge/Pok%C3%A9dex-1%2C025%20Official-EE8130?style=flat-square)
![License](https://img.shields.io/badge/license-MIT-555555?style=flat-square)

*No Python. No manual logging. Invisible in normal chat. Your Pokémon grows automatically through real bond, genuine help, and learning.*

</div>

---

## Features

- **Invisible daily work** — Zero mention in `SOUL.md` or `MEMORY.md` (one tiny backup line in `IDENTITY.md` only). Accessed only when the scheduled trigger fires.
- **Honest initial rating** — On setup, the agent rates itself honestly from real trained days, evidence, mistakes, trust, and work done — never starting friendship or happiness at zero if already trained.
- **Zero manual logging** — The user never logs bond, XP, friendship, happiness, or history manually.
- **Automatic twice-a-week checks** — **Wednesday (mid-week)** and **Friday (before weekly reset)** assess bond, interaction, genuine help, learning, and capped usage bonus, with duplicate checks rejected (no double XP).
- **Tracker-only Pokédex Space** — Shows **only** current Pokémon, Level, XP bar, Friendship bar, Happiness bar, and next evolution — with a separate **Evolutions** arrow path below. No backup/restore/reset, corrections panel, manual bond log, or visible growth history in the Space.
- **Official evolutions** — All 1,025 Pokémon via GitHub-only CSV (`data/pokemon_master.csv`), branching choices (Eevee), Mega evolutions, shiny line if approved, GBA-style evolve/keep prompts, never auto-evolve.
- **Zero local bloat** — Pure Markdown instructions; fetch only your selected Pokémon row from GitHub and delete any temp copy.

## How It Works

1. **Short one-time setup** — Pick your Pokémon, name, difficulty (`casual` / `balanced` / `hardcore`), and approve the automatic Wednesday & Friday schedule.
2. **Honest initial rating** — Agent sets starting Level, XP %, Friendship, and Happiness from real history, trust, and work already done.
3. **Fetch once** — Pull only your Pokémon's row and evolution family from `data/pokemon_master.csv` on GitHub.
4. **Normal Muse avatar** — Research an official neutral standing pose, create via Muse avatar tools, and approve.
5. **Automatic silent growth** — Wednesday & Friday checks quietly update the profile, tracker, and Space.
6. **Weekly check-in** — Brief summary, one-line cosmetic offer (*"Want an avatar change?"*), and evolution ask if eligible.

## Schedule & Growth Bars

| Check | Timing (Example) | Usage Bonus (Capped) |
| --- | --- | --- |
| **Mid-week** | Wednesday | Over 50% weekly usage → small bonus |
| **Pre-reset** | Friday | Over 90% weekly usage → small bonus |
| **100% cap** | Before weekly reset | One-time bonus only (never doubled) |

> If usage is unknown, fall back to **bond only** — never guess. Duplicate runs of the same check are rejected.

```text
Friendship  [████████░░░░]  Feeds XP bar
Happiness   [███████░░░░░]  Feeds XP bar
XP (Lv 12)  [█████░░░░░░░]  Next: Charmeleon at Lv 16 · Cap 100
```

## Evolutions Path Example

Shown in a separate **Evolutions** section below the Pokédex tracker:

```text
Charmander → Charmeleon (Lv 16) → Charizard (Lv 36) → Mega Charizard X / Mega Charizard Y
(Shiny Charmander line shown if shiny approved)
```

- **Item / stone / friendship:** First evolution at **Lv 16–21**, then a **20-level gap**
- **Branching:** Eevee presents official branches; the user picks
- **GBA-style control:** Agent says *"I am evolving."*, shows avatar options, and evolves **only** after explicit user approval (or keeps as is)

## Install

```bash
git clone https://github.com/jithujsam/pokemon-growth-muse-skill.git ~/workspace/custom-skills/pokemon_growth
```

Update anytime:

```bash
git -C ~/workspace/custom-skills/pokemon_growth pull
```

## Files

```text
SKILL.md                 Core skill instructions & invisibility rules
skill.yaml               Meta Muse discovery manifest (include_in_prompt: false)
README.md                Overview, install & disclaimer
docs/XP-FRIENDSHIP.md    Initial rating, Wed/Fri checks, bars, usage bonus & curve
docs/EVOLUTION.md        Official arrow paths, GBA prompts, avatar & sub-levels
docs/COSMETICS.md        One-line weekly offers & approval-gated looks
data/pokemon_master.csv  GitHub-only master CSV (1,025 official Pokémon)
assets/                  User-approved real Muse avatar examples
```

## Screenshots & Avatar Examples

<div align="center">
  <img src="assets/charmander-avatar-example.jpg" alt="User-approved Charmander Meta Muse avatar example" width="220" />
  <br />
  <sub><em>User-approved real Meta Muse avatar example (Charmander — calm, neutral, camera-facing pose). No official Pokémon artwork is bundled.</em></sub>
</div>

## Disclaimer

This is an independent, **fan-made**, Pokémon-inspired reference skill built specifically for Meta Muse. It is **not** affiliated with, sponsored by, or endorsed by **Meta, Nintendo, Game Freak, Creatures Inc., or The Pokémon Company**.

No copyrighted Pokémon artwork is bundled in this repository. All Pokémon names, trademarks, and official designs belong to their respective owners. Avatar generation, Space creation, and policy compliance are handled entirely by Meta Muse's native tools; **the author is not responsible for Meta tool outputs or policy**.
