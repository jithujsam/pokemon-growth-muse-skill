# Avatar Look, Neutral Pose & Card-Inspired Design Workflow

Pokémon Growth treats visual quality and realism as a dedicated workflow category — especially so **single-stage (non-evolving)** and **final-stage** Pokémon stay fresh, rewarding, and authentic over time without ever inventing fake evolutions.

## 1. Browser Image Lookup & Neutral Pose Rubric

When the user picks a Pokémon (or accepts one of the agent's suggestions), the Meta Muse agent **must use its browser** to verify official references and pick a **calm, neutral, standing portrait looking at the camera**.

### Accept
- Calm standing or resting neutral posture
- Front-facing or gentle three-quarter view looking toward the camera
- Full body cleanly framed with clear silhouette and recognisable markings
- Official `pokemon.com` Pokédex portrait or official **Pokémon HOME** neutral 3D render (`other/home/{dex}.png`)

### Reject
- Mid-move, mid-attack, flame-breathing, lightning-burst, or projectile poses
- Jumping, dodging, tumbling, or extreme mid-air action frames
- Heavy motion blur, extreme perspective distortion, or cropped limbs
- Fan-made redesigns, invented anatomy, or custom fan-recoloured shiny images (`other/official-artwork/shiny/`)

### User-Supplied Pose Examples
When a user shares example images showing the calm, subtle mood or angle they prefer:
- Record those references in `profile.json -> avatar.pose_spec.user_examples` (via `--pose-example`).
- Use them as framing/mood guidance while keeping the avatar faithful to the official Pokémon species design.

## 2. Six Categories of the Visual Look Workflow

Run `python3 scripts/pokedex.py look-inventory --profile-dir pokedex/<agent-id>` to see every visual option available for that species:

1. **Official Neutral Portrait Styles** — Switch between verified calm official references (`pokemon.com` standing portrait, Pokémon HOME neutral 3D render, and verified official Pokémon HOME shiny render).
2. **Canonical Special & Regional Forms** — Track official Regional, Mega, or Gigantamax forms clearly labelled as forms/transformations — **never** ordinary evolution.
3. **Collectible Card-Inspired Frames** — Original CSS border and finish styles inspired by classic trading-card tiers (without copying copyrighted card artwork or logos):
   - *Classic Card Frame (Matte)* — warm collectible card border
   - *Foil Holo Card Border* — subtle prismatic edge sheen
   - *Full-Bleed Illustration Frame* — edge-to-edge habitat showcase
   - *Gold Mastery Border* — prestigious metallic border earned at 5+ verified milestones
4. **Realistic Habitat Backdrops** — Grounded lighting environments (*Sunrise Lab*, *Starlit Route*, *Coastal Mist*, *Meadow Daylight*) placed **behind** the unmodified neutral standing Pokémon.
5. **Verified Official Shiny Variant** — Approval-gated switch to the species' official Pokémon HOME shiny render (`other/home/shiny/{dex}.png`).
6. **Seasonal Themes & Corner Badges** — Optional UI accents and collectible corner stamps kept cleanly outside the Pokémon's silhouette.

## 3. Keeping Single-Stage (Non-Evolving) Pokémon Rewarding

For Pokémon that do not evolve (e.g., Lapras):
- Never invent a fake evolution.
- Pair **prestige mastery milestones** (ribbons, crests, reliability streaks) with unlocked **card-inspired frames**, **neutral official portrait switches**, **realistic habitat backdrops**, **verified shiny preview**, and **seasonal themes**.
- Every look change still requires **explicit user approval** and never alters the Pokémon's species identity or counts as XP.
