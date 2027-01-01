<div align="center">

# Pokémon Growth

**Silent, reward-based Pokémon growth for Meta Muse**

![Platform](https://img.shields.io/badge/platform-Meta%20Muse-0A66C2?style=flat-square)
![Format](https://img.shields.io/badge/format-Text--Only%20Skill-2EA44F?style=flat-square)
![Dependencies](https://img.shields.io/badge/dependencies-None-6F42C1?style=flat-square)
![Dex](https://img.shields.io/badge/Pok%C3%A9dex-1%2C025%20Official-EE8130?style=flat-square)
![License](https://img.shields.io/badge/license-MIT-555555?style=flat-square)

*No Python. No daily bookkeeping. Invisible in normal chat. Your Pokémon grows through real bond, genuine help, and learning.*

</div>

---

## Features

- **Invisible daily work** — Zero mention in `SOUL.md` or `MEMORY.md` (one tiny backup line in `IDENTITY.md` only). Accessed only when the scheduled trigger fires.
- **Three game-style bars** — **Friendship** and **Happiness** feed the main **XP Bar** (Level 1–100 cap).
- **Twice-a-week silent checks** — Runs mid-week and one day before weekly reset (e.g., **Wednesday & Friday**) with built-in redundancy and zero duplicate XP.
- **Official evolutions** — Canonical chains for all 1,025 Pokémon via GitHub-only CSV (`data/pokemon_master.csv`), including branching (Eevee), GBA-style evolve/keep prompts, and pre-Mega meaningful accessories.
- **Optional Pokédex Space** — Built natively with Meta Muse artifact tools and linked to your profile, goals, and tracked items.
- **Zero local bloat** — Pure Markdown instructions; fetch only your selected Pokémon row from GitHub and delete any temp file.

## How It Works

1. **Short one-time setup** — Pick your Pokémon, name, difficulty (`casual` / `balanced` / `hardcore`), and approve the schedule.
2. **Fetch once** — Pull only your Pokémon's row and evolution family from `data/pokemon_master.csv` on GitHub.
3. **Normal Muse avatar** — Research an official neutral standing pose, create via Muse avatar tools, and approve.
4. **Silent growth** — On mid-week & pre-reset checks, Muse quietly evaluates bond, learning, and capped usage bonus.
5. **Weekly check-in** — Brief summary, one-line cosmetic offer (*"Want an avatar change?"*), and evolution ask if eligible.

## Schedule & Growth Bars

| Check | Timing (Example) | Usage Bonus (Capped) |
| --- | --- | --- |
| **Mid-week** | Wednesday | Over 50% weekly usage → small bonus |
| **Pre-reset** | Friday | Over 90% weekly usage → small bonus |
| **100% cap** | Before weekly reset | One-time bonus only (never doubled) |

> If usage is unknown, fall back to **bond only** — never guess.

```text
Friendship  [████████░░░░]  Feeds XP bar
Happiness   [███████░░░░░]  Feeds XP bar
XP (Lv 12)  [█████░░░░░░░]  Lv 1–16 easy · Lv 16–36 weeks w/ strong bond · Cap 100
```

## Evolution Example

- **Official levels:** Charmander → **Charmeleon (Lv 16)** → **Charizard (Lv 36)**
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
docs/XP-FRIENDSHIP.md    Schedule, bars, usage bonus, curve & anti-farming
docs/EVOLUTION.md        Official chains, GBA prompts, avatar & sub-levels
docs/COSMETICS.md        One-line weekly offers & approval-gated looks
data/pokemon_master.csv  GitHub-only master CSV (1,025 official Pokémon)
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
