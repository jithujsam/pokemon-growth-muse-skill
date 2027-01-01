# Data Schema Specification (`1.0.0`)

Every Meta Muse agent profile lives in its own isolated folder:

```text
pokedex/<agent-id>/
├── profile.json         # Identity, official avatar metadata, XP/level, evolution, abilities, badges, cosmetics
├── achievements.json    # Milestones and verified achievements
├── weekly-reviews.json  # Structured 7-day review records
├── weekly-log.md        # Rendered Markdown weekly report history
├── pokedex.md           # Rendered Markdown Pokédex card
└── pokedex.html         # Rendered game-inspired HTML Pokédex view
```

All JSON files are valid UTF-8 JSON (and therefore valid YAML 1.2) and carry `"schema_version": "1.0.0"`.

## `profile.json`

### Top-level keys

- `schema_version`: `"1.0.0"`
- `meta`: `created_at` (ISO date), `last_updated` (ISO date), `review_day` (weekday string), `review_cadence_days` (`7`), `disclaimer`
- `agent`: `id` (lowercase slug matching `^[a-z0-9][a-z0-9_-]{0,63}$`), `name`, `role`
- `avatar`:
  - `species`, `slug`, `dex_number` (int or `null` if unverified), `form`
  - `types`: string list
  - `official_page_url`, `official_artwork_url` (`https://` or `null`), `artwork_source_name`, `accessed_date`
  - `shiny_reference`: `{ description, official_reference_url, reference_source_name, is_official_shiny, info_url }` or `null`
  - `integrity_policy`: `"preserve-official-base-design"`
  - `bundled_copyrighted_assets`: must be `false`
- `progression`:
  - `starting_level`, `starting_baseline_xp`, `earned_xp`, `total_xp`, `level`
  - `level_curve`: `{ base_xp_per_level: 100, increment_per_band: 50, band_size: 10 }`
  - `xp_into_level`, `xp_for_next_level`, `xp_remaining_to_next`, `next_level_progress_percent`
  - `xp_tiers`: `{ small: 10, significant: 25, major: 50, exceptional: 100 }`
- `evolution`:
  - `chain_verified` (bool), `family_id`, `family_label`, `chain_stages` (list of stage slug lists for branching support)
  - `current_stage` (int or `null`), `can_evolve` (bool or `null`)
  - `next_evolutions` (canonical targets + thematic agent criteria)
  - `special_forms` (Mega / Gigantamax / regional transformations — **never** ordinary evolution)
  - `mastery_milestones` (used when `can_evolve` is `false`)
  - `verified_source`, `accessed_date`
  - `history`: chronological events (`initialized`, `evolved`)
  - `pending_evolution_approval`: approval object or `null`
- `abilities`: list of `{ name, meaning, evidence[], date_unlocked, last_updated, confidence }` where `confidence` is `emerging | established | strong`
- `badges`: list of earned badges
- `cosmetics`:
  - `active`: `{ variant ("standard"|"shiny"), frame, backdrop, theme, accessory_badges[], effect }`
  - `unlocked`: approved cosmetic items
  - `pending_suggestions`: awaiting user approval
  - `history`: `approved` / `declined` audit trail
- `learning_and_trust_log`: list of `{ type ("learning_opportunity"|"trust_issue"), date, summary, corrective_action, xp_deducted: 0 }`

## `achievements.json`

- `schema_version`: `"1.0.0"`
- `agent_id`: must match `profile.json` `agent.id`
- `categories`: user-extensible list of category labels
- `items`: list of milestone/achievement records:
  - `id` (unique within agent)
  - `name`, `category`, `description`, `completion_criteria`
  - `status`: `locked | in_progress | completed | verified`
  - `progress_percent`: `0–100` or `null` (checklist-only)
  - `progress_basis`: human-readable explanation of the percentage
  - `criteria_checklist`: list of `{ label, done }`
  - `evidence`: required non-empty string when `status` is `completed` or `verified`
  - `dedup_key`: anti-XP-farming fingerprint
  - `date_started`, `date_completed`, `last_progress_date`
  - `xp_reward`: positive integer
  - `xp_tier`: `small | significant | major | exceptional | custom`
  - `unlocks`: optional `{ badge, ability }` (evolution/cosmetics are always approval-gated)

## Export Bundle (`export`)

`export_profile` emits a single JSON document with:

- `export_format`: `"pokemon-growth-portable-bundle"`
- `schema_version`, `exported_at`, `agent_id`, `species`
- `manifest`: `{ sha256, achievement_count, weekly_review_count, includes_private_logs: false, includes_copyrighted_assets: false }`
- `data`: `{ profile, achievements, weekly_reviews }`

Run `python3 scripts/pokedex.py verify-export --bundle <file>` to verify the SHA-256 checksum.
