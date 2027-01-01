# Pokédex Space Design Spec

Every Meta Muse agent must build the **same consistent Pokédex Space** — never its own random design.

Reference screenshots:
- Main device: `assets/pokedex-reference.png`
- Main evolution line: `assets/evolutions-reference.png`
- Special forms & shiny card: `assets/evolutions-forms-reference.png`

## 1. Handheld Pokédex Device (Top Section)

- **Space identity emoji:** Use the **same emoji already set for the Muse avatar** so the Space feels cohesive and recognisable. If none is set, use a simple handheld/gaming icon (e.g., `🎮` or `📟`) rather than a random unrelated animal emoji.
- **Shell:** Red handheld Pokédex device, rounded corners, clean padding.
- **Top bar:** Large glowing **blue circular lens**, three small indicator lights (**red, yellow, green**), and subtle **speaker slits**.
- **Cream LCD screen:** Crisp, readable inset display showing:
  - **Header (generic adaptable data only):** Agent name, Pokémon species, National Dex number, type(s), and a **black level badge**. *(Do not add hardcoded species flavour chips like "Tail flame: strong".)*
  - **Hero avatar:** Large, centered, user-approved live Muse avatar image. Never leave empty; use a clean silhouette only if temporarily unavailable.
  - **Three segmented bars** (label + numeric/percent values shown):
    - **XP bar** — orange segmented bar
    - **Friendship bar** — red segmented bar
    - **Happiness bar** — teal segmented bar
  - **Dashed next-evolution strip:** Small thumbnail, next stage name, and levels to go.
  - **Footer line:** Difficulty mode, scheduled checks, and weekly reset summary.

## 2. Separate `Evolutions` Section (Below Device)

- **Dark background**, clean spacing, mobile-first, zero horizontal overflow.
- **Heading:** `Evolutions`
- **Subtitle:** `Every form [Agent Name] can grow into`
- **Cream rounded cards** with the official image centered and large, bold name, and a **gold label**:
  - `Starting Form`, level tag, `Mega Evolution`, `Gigantamax Form`, `Dynamax`, `Primal`, `Origin`, regional, branch, or species-specific form *(example only: Greninja → Ash-Greninja via Battle Bond)*.
- **Orange downward arrow** connecting main-line cards (`Base → Stage 1 → Stage 2`).
- **Current form:** Red border and badge `[AGENT NAME] IS HERE`.
- **Special forms:** Include only official forms that actually exist for the selected Pokémon. Never invent forms.
- **Shiny line:** Placed last inside a **dashed gold border card** (only if shiny is official / approved).

## 3. Asset & Audit Rules

- Fetch official data and images for the selected Pokémon family, verify each image matches the exact form with a clean background, and **bundle locally inside the Space** — never hotlink, never use emoji placeholders.
- **Screenshot audit before done:** Inspect the Space visually to confirm the hero avatar and **every evolution card image render cleanly (0 broken images)**.

## 4. Tracker Only — Never Include

- Manual bond/XP log forms
- Visible growth history
- Backup, restore, or reset controls
- Corrections panel
