"""Zero-dependency core engine for Pokémon Growth — Universal Muse Skill.

Uses only Python 3 standard library modules so any Muse user can run,
validate, render, and export independent agent Pokédex profiles without
installing external packages or running a database.
"""

from __future__ import annotations

import csv
import hashlib
import json
import math
import re
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any

SCHEMA_VERSION = "1.1.0"
SUPPORTED_SCHEMA_VERSIONS = ("1.0.0", "1.1.0")

REPO_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = REPO_ROOT / "data"
SPECIES_CATALOG_PATH = DATA_DIR / "species_catalog.json"
COSMETIC_CATALOG_PATH = DATA_DIR / "cosmetic_catalog.json"
WORKFLOW_CONFIG_PATH = DATA_DIR / "workflow_config.json"
MASTER_CSV_PATH = DATA_DIR / "pokemon_master.csv"

_MASTER_CSV_CACHE: dict[str, dict[str, Any]] | None = None
_MASTER_BY_PARENT: dict[str, list[dict[str, Any]]] | None = None

VALID_STATUSES = ("locked", "in_progress", "completed", "verified")
VALID_CONFIDENCE = ("emerging", "established", "strong")
VALID_APPROVAL_STATUSES = ("pending", "approved", "declined", "applied")
VALID_DIFFICULTY_MODES = ("casual", "balanced", "hardcore")

DEFAULT_CATEGORIES = [
    "Research and discovery",
    "Problem solving",
    "Execution and delivery",
    "Learning and capability",
    "Reliability and quality",
    "Project completion",
    "Collaboration and coordination",
    "Innovation and initiative",
]

XP_TIERS = {
    "small": 10,
    "significant": 25,
    "major": 50,
    "exceptional": 100,
}

DEFAULT_LEVEL_CURVE = {
    "base_xp_per_level": 100,
    "increment_per_band": 50,
    "band_size": 10,
}

SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9_-]{0,63}$")


class PokedexError(ValueError):
    """Raised when a profile operation violates schema or integrity rules."""


def utc_today() -> str:
    return datetime.now(timezone.utc).date().isoformat()


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def parse_iso_date(value: str) -> date:
    try:
        return date.fromisoformat(value[:10])
    except Exception as exc:
        raise PokedexError(f"Invalid ISO date: {value!r}") from exc


def slugify(text: str) -> str:
    cleaned = re.sub(r"[^a-z0-9]+", "-", text.strip().lower()).strip("-")
    if not cleaned:
        raise PokedexError(f"Cannot derive a safe identifier from {text!r}")
    return cleaned[:64]


def validate_agent_id(agent_id: str) -> str:
    if not SLUG_RE.match(agent_id):
        raise PokedexError(
            f"Invalid agent_id {agent_id!r}. Use lowercase letters, digits, '-' or '_' (max 64 chars)."
        )
    return agent_id


def load_json(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def save_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        json.dump(payload, handle, indent=2, ensure_ascii=False)
        handle.write("\n")


def load_species_catalog() -> dict[str, Any]:
    return load_json(SPECIES_CATALOG_PATH)


def load_cosmetic_catalog() -> dict[str, Any]:
    return load_json(COSMETIC_CATALOG_PATH)


def load_workflow_config() -> dict[str, Any]:
    return load_json(WORKFLOW_CONFIG_PATH)


def get_difficulty_rules(mode: str = "balanced") -> dict[str, Any]:
    key = mode.strip().lower()
    if key not in VALID_DIFFICULTY_MODES:
        raise PokedexError(
            f"Invalid difficulty_mode {mode!r}. Choose one of: {', '.join(VALID_DIFFICULTY_MODES)}"
        )
    wf = load_workflow_config()
    return dict(wf["difficulty_modes"][key])


def get_onboarding_interview() -> list[dict[str, Any]]:
    return list(load_workflow_config()["onboarding_interview"])


def _build_portrait_styles(species_info: dict[str, Any]) -> list[dict[str, Any]]:
    """Build verified calm, standing, camera-facing official portrait options (no action poses)."""
    styles: list[dict[str, Any]] = []
    dex = species_info.get("dex_number")
    std_url = species_info.get("official_artwork_url")
    if std_url:
        styles.append(
            {
                "id": "portrait-official-pokedex",
                "label": "Official Pokédex Standing Portrait",
                "source_name": species_info.get("artwork_source_name") or "Official Pokémon Pokédex (pokemon.com)",
                "url": std_url,
                "pose": "standing_neutral_camera_facing",
                "is_official": True,
                "is_shiny": False,
            }
        )
    if dex:
        styles.append(
            {
                "id": "portrait-pokemon-home",
                "label": "Pokémon HOME Neutral 3D Render",
                "source_name": "Pokémon HOME render via PokéAPI/sprites",
                "url": f"https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/other/home/{int(dex)}.png",
                "pose": "standing_neutral_camera_facing",
                "is_official": True,
                "is_shiny": False,
            }
        )
    shiny = species_info.get("shiny") or {}
    if shiny.get("is_official_shiny") and shiny.get("official_reference_url"):
        styles.append(
            {
                "id": "portrait-pokemon-home-shiny",
                "label": "Pokémon HOME Official Shiny Render",
                "source_name": shiny.get("reference_source_name") or "Pokémon HOME shiny render via PokéAPI/sprites",
                "url": shiny["official_reference_url"],
                "pose": "standing_neutral_camera_facing",
                "is_official": True,
                "is_shiny": True,
            }
        )
    return styles


def compute_look_inventory(profile: dict[str, Any]) -> dict[str, Any]:
    """Summarize all available forms, neutral portrait styles, card-inspired frames, and looks for a Pokémon."""
    cos_items = load_cosmetic_catalog()["items"]
    avatar = profile["avatar"]
    evo = profile["evolution"]
    shiny_ok = bool((avatar.get("shiny_reference") or {}).get("is_official_shiny"))
    portraits = avatar.get("portrait_styles") or _build_portrait_styles(
        {
            "dex_number": avatar.get("dex_number"),
            "official_artwork_url": avatar.get("official_artwork_url"),
            "artwork_source_name": avatar.get("artwork_source_name"),
            "shiny": avatar.get("shiny_reference"),
        }
    )

    counts: dict[str, int] = {}
    for item in cos_items:
        if item.get("requires_verified_shiny") and not shiny_ok:
            continue
        cat = item.get("workflow_category", "other")
        counts[cat] = counts.get(cat, 0) + 1

    canonical_forms_count = 1 + len(evo.get("special_forms", []))
    total_looks = len(portraits) + len(evo.get("special_forms", [])) + sum(counts.values())

    return {
        "species": avatar["species"],
        "is_non_evolving": evo.get("can_evolve") is False,
        "pose_requirement": "standing_neutral_camera_facing",
        "counts": {
            "official_portrait_styles": len(portraits),
            "canonical_forms_including_standard": canonical_forms_count,
            "card_inspired_frames": counts.get("card_inspired_frames", 0),
            "environment_backdrops": counts.get("environment_backdrops", 0),
            "official_shiny_variants": counts.get("official_shiny", 0),
            "seasonal_and_badges": counts.get("seasonal_and_badges", 0),
            "total_visual_options": total_looks,
        },
        "portrait_styles": portraits,
        "special_forms": evo.get("special_forms", []),
        "single_stage_note": (
            f"{avatar['species']} keeps its evolution honest (no invented evolution). "
            f"It can still rotate through {total_looks} visual combinations across neutral official portraits, "
            "card-inspired frames, realistic habitat backdrops, shiny preview, and seasonal themes."
            if evo.get("can_evolve") is False
            else None
        ),
    }


def build_space_manifest(profile: dict[str, Any]) -> dict[str, Any]:
    """Build the Meta Muse Space web app manifest for automatic Pokédex Space creation on install."""
    agent = profile["agent"]
    avatar = profile["avatar"]
    wf = load_workflow_config()["muse_space"]
    title = wf["default_title_pattern"].format(agent_name=agent["name"], species=avatar["species"])
    return {
        "manifest_version": SCHEMA_VERSION,
        "platform": "Meta Muse",
        "space_type": wf["space_type"],
        "auto_create_on_install": True,
        "title": title,
        "agent_id": agent["id"],
        "species": avatar["species"],
        "dex_number": avatar.get("dex_number"),
        "entry_file": wf["entry_template"],
        "sync_files": list(wf["sync_files"]),
        "pose_policy": "standing_neutral_camera_facing",
        "difficulty_mode": profile["progression"].get("difficulty_mode", "balanced"),
        "requires_safe_confirmation_if_existing": True,
    }


def normalize_species_key(species: str) -> str:
    return slugify(species)


def _load_master_csv() -> tuple[dict[str, dict[str, Any]], dict[str, list[dict[str, Any]]]]:
    """Lazy-load data/pokemon_master.csv (all 1,025+ official Pokémon) using Python stdlib csv."""
    global _MASTER_CSV_CACHE, _MASTER_BY_PARENT
    if _MASTER_CSV_CACHE is not None and _MASTER_BY_PARENT is not None:
        return _MASTER_CSV_CACHE, _MASTER_BY_PARENT
    by_slug: dict[str, dict[str, Any]] = {}
    by_parent: dict[str, list[dict[str, Any]]] = {}
    if MASTER_CSV_PATH.exists():
        with MASTER_CSV_PATH.open("r", encoding="utf-8", newline="") as handle:
            for row in csv.DictReader(handle):
                slug = (row.get("slug") or "").strip().lower()
                if not slug:
                    continue
                by_slug[slug] = row
                parent = (row.get("evolves_from_dex") or "").strip()
                if parent:
                    by_parent.setdefault(parent, []).append(row)
    _MASTER_CSV_CACHE = by_slug
    _MASTER_BY_PARENT = by_parent
    return by_slug, by_parent


def _master_row_to_species(row: dict[str, Any], by_parent: dict[str, list[dict[str, Any]]]) -> dict[str, Any]:
    dex = int(row["dex_number"])
    dex_str = str(dex)
    slug = row["slug"]
    name = row["name"]
    types = [t for t in (row.get("types") or "").split("|") if t]
    children = by_parent.get(dex_str, [])
    next_evos = [
        {
            "to": c["slug"],
            "to_name": c["name"],
            "to_dex_number": int(c["dex_number"]),
            "trigger": "milestone",
            "canonical_condition": "Verified canonical evolution (confirm exact game trigger via PokéAPI/Bulbapedia)",
            "min_level": 16 if not (row.get("evolves_from_dex") or "").strip() else 32,
            "recommended_agent_criteria": [
                "Complete verified meaningful milestones under your chosen difficulty mode",
                "Obtain explicit user approval before evolving",
            ],
        }
        for c in children
    ]
    can_evolve = bool(children)
    stage = 1 if not (row.get("evolves_from_dex") or "").strip() else 2
    return {
        "dex_number": dex,
        "slug": slug,
        "name": name,
        "form": "Standard",
        "types": types,
        "category": row.get("category") or "Pokémon",
        "color": row.get("color") or "",
        "canonical_abilities": [],
        "evolution_family": f"chain-{row.get('evolution_chain_id') or slug}",
        "evolution_stage": stage,
        "can_evolve": can_evolve,
        "official_page_url": row.get("official_page_url"),
        "official_artwork_url": row.get("official_artwork_url"),
        "artwork_source_name": "Official Pokémon Pokédex (pokemon.com)",
        "pixel_sprite_url": row.get("pixel_sprite_url"),
        "shiny": {
            "description": f"Official {name} shiny palette — verify against the linked Pokémon HOME reference.",
            "official_reference_url": row.get("home_shiny_url"),
            "reference_source_name": "Pokémon HOME shiny render via PokéAPI/sprites",
            "is_official_shiny": True,
            "info_url": f"https://bulbapedia.bulbagarden.net/wiki/{name.replace(' ', '_')}_(Pok%C3%A9mon)",
        },
        "verified_source": f"data/pokemon_master.csv (PokeAPI CSV, Dex #{dex:04d})",
        "accessed_date": "2027-01-01",
        "special_forms": [],
        "next_evolutions": next_evos,
        "mastery_milestones": (
            [f"{name} Mastery Ribbon: Complete 5 verified high-impact milestones"]
            if not can_evolve
            else []
        ),
        "accent_color": "#5B7DB1",
        "chain_verified": True,
    }


def resolve_species(species: str, custom_species: dict[str, Any] | None = None) -> dict[str, Any]:
    """Return verified catalog species data, master CSV row (1,025+ Pokémon), user JSON, or an honest stub."""
    if custom_species:
        required = ("name", "dex_number", "types", "official_artwork_url", "official_page_url", "verified_source")
        missing = [k for k in required if not custom_species.get(k)]
        if missing:
            raise PokedexError(f"Custom verified species is missing required fields: {', '.join(missing)}")
        entry = dict(custom_species)
        entry.setdefault("slug", normalize_species_key(entry["name"]))
        entry.setdefault("form", "Standard")
        entry.setdefault("category", "Pokémon")
        entry.setdefault("canonical_abilities", [])
        entry.setdefault("evolution_family", f"{entry['slug']}-family")
        entry.setdefault("evolution_stage", 1)
        entry.setdefault("next_evolutions", [])
        entry.setdefault("special_forms", [])
        entry.setdefault("mastery_milestones", [])
        entry.setdefault("can_evolve", bool(entry["next_evolutions"]))
        entry.setdefault("artwork_source_name", "User-provided official reference")
        entry.setdefault("accessed_date", utc_today())
        entry.setdefault("accent_color", "#5B7DB1")
        entry["chain_verified"] = True
        return entry

    catalog = load_species_catalog()
    key = normalize_species_key(species)
    if key in catalog["species"]:
        entry = dict(catalog["species"][key])
        entry["chain_verified"] = True
        return entry

    by_slug, by_parent = _load_master_csv()
    if key in by_slug:
        return _master_row_to_species(by_slug[key], by_parent)

    # Never invent Pokédex numbers, types, shiny colours, or evolutions for uncatalogued Pokémon.
    display = species.strip().title()
    return {
        "dex_number": None,
        "slug": key,
        "name": display,
        "form": "Standard",
        "types": [],
        "category": "Unverified species entry",
        "canonical_abilities": [],
        "evolution_family": None,
        "evolution_stage": None,
        "can_evolve": None,
        "official_page_url": None,
        "official_artwork_url": None,
        "artwork_source_name": "Pending official source verification",
        "shiny": None,
        "verified_source": None,
        "accessed_date": None,
        "special_forms": [],
        "next_evolutions": [],
        "mastery_milestones": [],
        "accent_color": "#5B7DB1",
        "chain_verified": False,
    }


def xp_needed_for_level(level: int, curve: dict[str, int] | None = None) -> int:
    """XP required to advance from `level` to `level + 1`."""
    if level < 1:
        raise PokedexError("Level must be >= 1.")
    cfg = {**DEFAULT_LEVEL_CURVE, **(curve or {})}
    base = int(cfg["base_xp_per_level"])
    step = int(cfg["increment_per_band"])
    band = max(1, int(cfg["band_size"]))
    band_index = (level - 1) // band
    return base + band_index * step


def total_xp_for_level(target_level: int, curve: dict[str, int] | None = None) -> int:
    """Cumulative XP threshold required to reach `target_level` (Level 1 = 0 XP)."""
    if target_level < 1:
        raise PokedexError("target_level must be >= 1.")
    return sum(xp_needed_for_level(lvl, curve) for lvl in range(1, target_level))


def compute_level_from_xp(total_xp: int, curve: dict[str, int] | None = None) -> dict[str, Any]:
    """Calculate level and progress bar metrics from cumulative XP."""
    if total_xp < 0:
        raise PokedexError("total_xp cannot be negative.")
    level = 1
    remaining = total_xp
    while True:
        needed = xp_needed_for_level(level, curve)
        if remaining < needed:
            pct = round((remaining / needed) * 100, 1) if needed > 0 else 0.0
            return {
                "level": level,
                "total_xp": total_xp,
                "xp_into_level": remaining,
                "xp_for_next_level": needed,
                "xp_remaining_to_next": needed - remaining,
                "next_level_progress_percent": pct,
            }
        remaining -= needed
        level += 1


def _evidence_fingerprint(title: str, evidence: str) -> str:
    norm = f"{title.strip().lower()}|{re.sub(r'\s+', ' ', evidence.strip().lower())}"
    return hashlib.sha256(norm.encode("utf-8")).hexdigest()[:16]


def _agent_paths(agent_dir: Path) -> dict[str, Path]:
    return {
        "profile": agent_dir / "profile.json",
        "achievements": agent_dir / "achievements.json",
        "weekly_reviews": agent_dir / "weekly-reviews.json",
        "weekly_log_md": agent_dir / "weekly-log.md",
        "pokedex_md": agent_dir / "pokedex.md",
        "pokedex_html": agent_dir / "pokedex.html",
    }


def load_agent(agent_dir: Path) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any]]:
    paths = _agent_paths(agent_dir)
    if not paths["profile"].exists():
        raise PokedexError(f"No profile.json found at {paths['profile']}")
    profile = load_json(paths["profile"])
    achievements = load_json(paths["achievements"]) if paths["achievements"].exists() else {"schema_version": SCHEMA_VERSION, "agent_id": profile["agent"]["id"], "categories": list(DEFAULT_CATEGORIES), "items": []}
    weekly_reviews = load_json(paths["weekly_reviews"]) if paths["weekly_reviews"].exists() else {"schema_version": SCHEMA_VERSION, "agent_id": profile["agent"]["id"], "reviews": []}
    return profile, achievements, weekly_reviews


def save_agent(
    agent_dir: Path,
    profile: dict[str, Any],
    achievements: dict[str, Any],
    weekly_reviews: dict[str, Any],
    *,
    updated_date: str | None = None,
) -> None:
    profile["meta"]["last_updated"] = updated_date or utc_today()
    paths = _agent_paths(agent_dir)
    save_json(paths["profile"], profile)
    save_json(paths["achievements"], achievements)
    save_json(paths["weekly_reviews"], weekly_reviews)


def sync_progression(profile: dict[str, Any], achievements: dict[str, Any]) -> dict[str, Any]:
    """Recompute total XP and level strictly from baseline + verified/completed evidence-backed achievements."""
    earned_xp = 0
    for item in achievements.get("items", []):
        if item.get("status") in ("completed", "verified"):
            reward = int(item.get("xp_reward", 0))
            if reward < 0:
                raise PokedexError(f"Negative XP reward is not allowed on {item.get('id')}.")
            earned_xp += reward

    baseline_xp = int(profile["progression"].get("starting_baseline_xp", 0))
    total_xp = baseline_xp + earned_xp
    curve = profile["progression"].get("level_curve", DEFAULT_LEVEL_CURVE)
    level_info = compute_level_from_xp(total_xp, curve)
    profile["progression"]["earned_xp"] = earned_xp
    profile["progression"]["total_xp"] = total_xp
    profile["progression"]["level"] = level_info["level"]
    profile["progression"]["xp_into_level"] = level_info["xp_into_level"]
    profile["progression"]["xp_for_next_level"] = level_info["xp_for_next_level"]
    profile["progression"]["xp_remaining_to_next"] = level_info["xp_remaining_to_next"]
    profile["progression"]["next_level_progress_percent"] = level_info["next_level_progress_percent"]
    return level_info


def _build_evolution_block(species_info: dict[str, Any], starting_stage_note: str | None = None) -> dict[str, Any]:
    family_id = species_info.get("evolution_family")
    catalog = load_species_catalog()
    family_meta = catalog["families"].get(family_id) if family_id else None
    chain_stages = family_meta["stages"] if family_meta else [[species_info["slug"]]]

    history = [
        {
            "event": "initialized",
            "date": utc_today(),
            "species": species_info["name"],
            "slug": species_info["slug"],
            "dex_number": species_info.get("dex_number"),
            "form": species_info.get("form", "Standard"),
            "note": starting_stage_note or f"Started Pokédex journey as {species_info['name']}.",
        }
    ]
    return {
        "chain_verified": bool(species_info.get("chain_verified", False)),
        "family_id": family_id,
        "family_label": family_meta["label"] if family_meta else f"{species_info['name']} (unverified chain)",
        "chain_stages": chain_stages,
        "current_stage": species_info.get("evolution_stage"),
        "can_evolve": species_info.get("can_evolve"),
        "next_evolutions": species_info.get("next_evolutions", []),
        "special_forms": species_info.get("special_forms", []),
        "mastery_milestones": species_info.get("mastery_milestones", []),
        "verified_source": species_info.get("verified_source"),
        "accessed_date": species_info.get("accessed_date"),
        "history": history,
        "pending_evolution_approval": None,
    }


def init_profile(
    root_dir: Path,
    agent_id: str,
    agent_name: str,
    species: str,
    *,
    role: str = "General AI Agent",
    starting_level: int = 1,
    review_day: str = "Sunday",
    form: str | None = None,
    difficulty_mode: str = "balanced",
    art_style: str = "official_2d",
    focus_areas: list[str] | None = None,
    pose_examples: list[str] | None = None,
    preferred_card_style: str | None = None,
    created_date: str | None = None,
    custom_species: dict[str, Any] | None = None,
    level_curve: dict[str, int] | None = None,
    overwrite: bool = False,
) -> Path:
    """Create a brand-new, isolated Pokédex profile directory for a Meta Muse agent."""
    safe_id = validate_agent_id(agent_id)
    if starting_level < 1:
        raise PokedexError("starting_level must be >= 1.")
    diff_rules = get_difficulty_rules(difficulty_mode)
    diff_key = difficulty_mode.strip().lower()

    agent_dir = root_dir / safe_id
    if (agent_dir / "profile.json").exists() and not overwrite:
        raise PokedexError(f"Profile for agent {safe_id!r} already exists at {agent_dir}. Refusing to overwrite.")

    today = created_date or utc_today()
    species_info = resolve_species(species, custom_species=custom_species)
    selected_form = form or species_info.get("form") or "Standard"
    curve = {**DEFAULT_LEVEL_CURVE, **(level_curve or {})}
    baseline_xp = total_xp_for_level(starting_level, curve)
    portrait_styles = _build_portrait_styles(species_info)

    evolved_note = None
    if species_info.get("evolution_stage") and species_info["evolution_stage"] > 1:
        evolved_note = (
            f"Started as an already-evolved Pokémon ({species_info['name']}, stage "
            f"{species_info['evolution_stage']}); canonical family retained without forcing a previous-stage reset."
        )
    elif species_info.get("can_evolve") is False:
        evolved_note = (
            f"Started as {species_info['name']}, which does not evolve further. "
            "Mastery milestones and the visual look/card-frame workflow are used instead of invented evolutions."
        )

    profile: dict[str, Any] = {
        "schema_version": SCHEMA_VERSION,
        "meta": {
            "platform": "Meta Muse",
            "created_at": today,
            "last_updated": today,
            "review_day": review_day,
            "review_cadence_days": 7,
            "disclaimer": (
                "Fan-made Pokémon-inspired growth profile built specifically for Meta Muse. "
                "Not affiliated with or endorsed by Meta, Nintendo, Game Freak, Creatures Inc., or The Pokémon Company."
            ),
        },
        "agent": {
            "id": safe_id,
            "name": agent_name.strip(),
            "role": role.strip(),
        },
        "onboarding": {
            "completed": True,
            "interview_date": today,
            "pokemon_choice": species_info["name"],
            "focus_areas": list(focus_areas or [role.strip()]),
            "difficulty_mode": diff_key,
            "art_style": art_style,
            "pose_preference": "standing_neutral_camera_facing",
            "user_pose_examples": list(pose_examples or []),
            "preferred_card_style": preferred_card_style,
            # Must ONLY become true after an actual browser check succeeds.
            "browser_verified": False,
        },
        "muse_space": {
            "enabled": True,
            "auto_create_on_install": True,
            "space_type": "pokedex_web_app",
            "title": f"{agent_name.strip()}'s Pokédex — {species_info['name']}",
            "entry_file": "pokedex.html",
            "space_id": None,
            # Must ONLY become "synced" after artifact.create_web_* / artifact.edit succeeds.
            "sync_status": "ready_to_create",
            "last_synced_at": None,
        },
        "avatar": {
            "species": species_info["name"],
            "slug": species_info["slug"],
            "dex_number": species_info.get("dex_number"),
            "form": selected_form,
            "types": species_info.get("types", []),
            "category": species_info.get("category"),
            "canonical_abilities": species_info.get("canonical_abilities", []),
            "accent_color": species_info.get("accent_color", "#5B7DB1"),
            "official_page_url": species_info.get("official_page_url"),
            "official_artwork_url": species_info.get("official_artwork_url"),
            "artwork_source_name": species_info.get("artwork_source_name"),
            "accessed_date": species_info.get("accessed_date") or today,
            "shiny_reference": species_info.get("shiny"),
            "live_avatar": {
                "set": False,
                "source": None,
                "art_style": art_style,
                "reference_urls": [],
                "updated_at": None,
                "note": "Official artwork URL is NOT the live Muse avatar until avatar.set succeeds.",
            },
            "pose_spec": {
                "style": "standing_neutral_camera_facing",
                # Must ONLY become true after an actual browser/image verification confirms neutral pose.
                "pose_verified": False,
                "reject_action_poses": True,
                "notes": "Calm, neutral, standing Pokémon looking at the camera — not mid-move or mid-attack.",
                "user_examples": list(pose_examples or []),
            },
            "portrait_styles": portrait_styles,
            "active_portrait_id": portrait_styles[0]["id"] if portrait_styles else None,
            "integrity_policy": "preserve-official-base-design",
            "bundled_copyrighted_assets": False,
        },
        "progression": {
            "difficulty_mode": diff_key,
            "difficulty_label": diff_rules["label"],
            "difficulty_rules": diff_rules,
            "starting_level": starting_level,
            "starting_baseline_xp": baseline_xp,
            "earned_xp": 0,
            "total_xp": baseline_xp,
            "level": starting_level,
            "level_curve": curve,
            "xp_into_level": 0,
            "xp_for_next_level": xp_needed_for_level(starting_level, curve),
            "xp_remaining_to_next": xp_needed_for_level(starting_level, curve),
            "next_level_progress_percent": 0.0,
            "xp_tiers": dict(XP_TIERS),
        },
        "evolution": _build_evolution_block(species_info, starting_stage_note=evolved_note),
        "abilities": [],
        "badges": [],
        "cosmetics": {
            "active": {
                "variant": "standard",
                "frame": None,
                "backdrop": None,
                "theme": None,
                "accessory_badges": [],
                "effect": None,
            },
            "unlocked": [],
            "pending_suggestions": [],
            "history": [],
        },
        "learning_and_trust_log": [],
    }
    profile["meta"]["weekly_review_schedule"] = {"status": "unasked", "timezone": None, "cron": None, "recorded_at": None}
    profile["evolution"]["history"][0]["date"] = today

    def _concrete_checklist(area: str) -> tuple[str, list[dict[str, Any]]]:
        low = area.lower()
        if any(k in low for k in ("web", "frontend", "html", "css", "js", "javascript", "react", "site")):
            return (
                f"Build and verify a working first web page for {area}, with live preview or saved repo link as evidence.",
                [
                    {"label": "Review HTML/CSS/JS fundamentals for the page layout", "done": False},
                    {"label": "Build a clean, responsive static page", "done": False},
                    {"label": "Verify it loads cleanly and attach screenshot or URL evidence", "done": False},
                ],
            )
        if any(k in low for k in ("research", "study", "learn", "read")):
            return (
                f"Produce a concise, source-cited summary covering key findings in {area}.",
                [
                    {"label": "Collect 3+ verified primary sources", "done": False},
                    {"label": "Write a concise takeaway summary with links", "done": False},
                ],
            )
        if any(k in low for k in ("write", "content", "blog", "post", "doc")):
            return (
                f"Draft, review, and finalize one published/ready-to-share piece for {area}.",
                [
                    {"label": "Outline core structure and key points", "done": False},
                    {"label": "Complete final draft and verify accuracy", "done": False},
                ],
            )
        return (
            f"Deliver and verify one real, evidence-backed outcome in {area}.",
            [
                {"label": f"Execute the first scoped deliverable for {area}", "done": False},
                {"label": f"Verify result and attach concrete evidence for {area}", "done": False},
            ],
        )

    seeded_items: list[dict[str, Any]] = []
    if focus_areas:
        xp_tier = "major" if diff_key == "hardcore" else ("significant" if diff_key == "balanced" else "small")
        xp_val = XP_TIERS[xp_tier]
        for idx, area in enumerate(focus_areas, start=1):
            clean_area = area.strip()
            if not clean_area:
                continue
            criteria_text, checklist = _concrete_checklist(clean_area)
            seeded_items.append(
                {
                    "id": f"ms-focus-{idx:02d}-{slugify(clean_area)[:24]}",
                    "name": f"First Verified Milestone: {clean_area}",
                    "category": "Project completion" if diff_key == "hardcore" else "Execution and delivery",
                    "description": f"Personalised starting milestone derived from onboarding focus area: {clean_area}.",
                    "completion_criteria": criteria_text,
                    "status": "in_progress",
                    "progress_percent": 0.0,
                    "progress_basis": f"0 of {len(checklist)} starting checklist steps completed.",
                    "criteria_checklist": checklist,
                    "evidence": None,
                    "dedup_key": None,
                    "date_started": today,
                    "date_completed": None,
                    "xp_reward": xp_val,
                    "xp_tier": xp_tier,
                    "unlocks": {},
                }
            )

    achievements: dict[str, Any] = {
        "schema_version": SCHEMA_VERSION,
        "agent_id": safe_id,
        "categories": list(DEFAULT_CATEGORIES),
        "items": seeded_items,
    }

    weekly_reviews: dict[str, Any] = {
        "schema_version": SCHEMA_VERSION,
        "agent_id": safe_id,
        "reviews": [],
    }

    save_agent(agent_dir, profile, achievements, weekly_reviews, updated_date=today)
    return agent_dir


def set_difficulty_mode(
    agent_dir: Path,
    mode: str,
    *,
    approved_by: str,
    updated_date: str | None = None,
) -> dict[str, Any]:
    """Update progression/evolution difficulty mode strictly with explicit user approval."""
    if not approved_by.strip():
        raise PokedexError("Explicit user approval (approved_by) is required to change difficulty mode.")
    rules = get_difficulty_rules(mode)
    key = mode.strip().lower()
    profile, achievements, weekly_reviews = load_agent(agent_dir)
    profile["progression"]["difficulty_mode"] = key
    profile["progression"]["difficulty_label"] = rules["label"]
    profile["progression"]["difficulty_rules"] = rules
    if "onboarding" in profile:
        profile["onboarding"]["difficulty_mode"] = key
    save_agent(agent_dir, profile, achievements, weekly_reviews, updated_date=updated_date or utc_today())
    return {"difficulty_mode": key, "label": rules["label"], "rules": rules, "approved_by": approved_by.strip()}


def record_space_sync(
    agent_dir: Path,
    *,
    space_id: str,
    title: str | None = None,
    synced_date: str | None = None,
) -> dict[str, Any]:
    """Record a real Meta Muse Space slug/ID after artifact.create_web_* or artifact.edit succeeds."""
    if not space_id.strip():
        raise PokedexError("space_id cannot be empty.")
    profile, achievements, weekly_reviews = load_agent(agent_dir)
    today = synced_date or utc_today()
    ms = profile.setdefault("muse_space", {})
    ms["space_id"] = space_id.strip()
    if title:
        ms["title"] = title.strip()
    ms["sync_status"] = "synced"
    ms["last_synced_at"] = today
    save_agent(agent_dir, profile, achievements, weekly_reviews, updated_date=today)
    return dict(ms)


def confirm_live_avatar(
    agent_dir: Path,
    *,
    source: str = "avatar.set",
    art_style: str | None = None,
    reference_urls: list[str] | None = None,
    updated_date: str | None = None,
) -> dict[str, Any]:
    """Record that the live Meta Muse avatar was updated via avatar.set after user approval."""
    profile, achievements, weekly_reviews = load_agent(agent_dir)
    today = updated_date or utc_today()
    live = profile["avatar"].setdefault("live_avatar", {})
    live["set"] = True
    live["source"] = source.strip() or "avatar.set"
    live["updated_at"] = today
    if art_style:
        live["art_style"] = art_style.strip()
        profile.setdefault("onboarding", {})["art_style"] = art_style.strip()
    if reference_urls:
        live["reference_urls"] = [u.strip() for u in reference_urls if u.strip()]
    live["note"] = f"Live Muse avatar confirmed via {live['source']}."
    save_agent(agent_dir, profile, achievements, weekly_reviews, updated_date=today)
    return dict(live)


def record_schedule_decision(
    agent_dir: Path,
    *,
    decision: str,
    timezone_name: str | None = None,
    cron_expression: str | None = None,
    updated_date: str | None = None,
) -> dict[str, Any]:
    """Record whether the user accepted or declined automatic weekly review scheduling."""
    if decision not in ("accepted", "declined"):
        raise PokedexError("decision must be 'accepted' or 'declined'.")
    profile, achievements, weekly_reviews = load_agent(agent_dir)
    today = updated_date or utc_today()
    sched = {
        "status": decision,
        "timezone": timezone_name,
        "cron": cron_expression,
        "recorded_at": today,
    }
    profile.setdefault("meta", {})["weekly_review_schedule"] = sched
    save_agent(agent_dir, profile, achievements, weekly_reviews, updated_date=today)
    return sched


def change_species(
    agent_dir: Path,
    new_species_name: str,
    *,
    approved_by: str,
    form: str | None = None,
    custom_species: dict[str, Any] | None = None,
    updated_date: str | None = None,
) -> dict[str, Any]:
    """Switch an agent's Pokémon species while preserving all milestones, XP, levels, abilities, badges, and logs."""
    if not approved_by.strip():
        raise PokedexError("Explicit user approval (approved_by) is required to change the Pokémon species.")

    profile, achievements, weekly_reviews = load_agent(agent_dir)
    species_info = resolve_species(new_species_name, custom_species=custom_species)
    today = updated_date or utc_today()
    old_name = profile["avatar"]["species"]
    old_slug = profile["avatar"]["slug"]
    new_portraits = _build_portrait_styles(species_info)

    profile["avatar"].update(
        {
            "species": species_info["name"],
            "slug": species_info["slug"],
            "dex_number": species_info.get("dex_number"),
            "form": form or species_info.get("form") or "Standard",
            "types": species_info.get("types", []),
            "category": species_info.get("category"),
            "canonical_abilities": species_info.get("canonical_abilities", []),
            "accent_color": species_info.get("accent_color", profile["avatar"].get("accent_color", "#5B7DB1")),
            "official_page_url": species_info.get("official_page_url"),
            "official_artwork_url": species_info.get("official_artwork_url"),
            "artwork_source_name": species_info.get("artwork_source_name"),
            "accessed_date": species_info.get("accessed_date") or today,
            "shiny_reference": species_info.get("shiny"),
            "portrait_styles": new_portraits,
            "active_portrait_id": new_portraits[0]["id"] if new_portraits else None,
            "live_avatar": {
                "set": False,
                "source": None,
                "art_style": profile["avatar"].get("live_avatar", {}).get("art_style", "official_2d"),
                "reference_urls": [],
                "updated_at": None,
                "note": "Species changed — run avatar.create/edit + user pick + avatar.set + avatar-confirm.",
            },
        }
    )
    profile["avatar"].setdefault("pose_spec", {})["pose_verified"] = False
    profile.setdefault("onboarding", {})["pokemon_choice"] = species_info["name"]
    profile["onboarding"]["browser_verified"] = False
    if "muse_space" in profile:
        profile["muse_space"]["title"] = f"{profile['agent']['name']}'s Pokédex — {species_info['name']}"

    new_evo = _build_evolution_block(species_info)
    old_history = list(profile["evolution"].get("history", []))
    old_history.append(
        {
            "event": "species_changed",
            "date": today,
            "from_species": old_name,
            "from_slug": old_slug,
            "species": species_info["name"],
            "slug": species_info["slug"],
            "dex_number": species_info.get("dex_number"),
            "approved_by": approved_by.strip(),
            "note": f"Switched species from {old_name} to {species_info['name']}; all milestones, XP, and level preserved.",
        }
    )
    new_evo["history"] = old_history
    profile["evolution"] = new_evo
    profile["cosmetics"]["active"]["variant"] = "standard"

    save_agent(agent_dir, profile, achievements, weekly_reviews, updated_date=today)
    return {
        "from_species": old_name,
        "to_species": species_info["name"],
        "dex_number": species_info.get("dex_number"),
        "milestones_preserved": len(achievements.get("items", [])),
        "total_xp_preserved": profile["progression"]["total_xp"],
        "level_preserved": profile["progression"]["level"],
        "approved_by": approved_by.strip(),
    }


def record_browser_verification(
    agent_dir: Path,
    *,
    verified_url: str,
    pose_verified: bool = True,
    verified_date: str | None = None,
) -> dict[str, Any]:
    """Record that an actual browser check verified the official species and calm standing pose."""
    if not verified_url.strip().startswith("https://"):
        raise PokedexError("verified_url must be an https:// URL from an actual browser check.")
    profile, achievements, weekly_reviews = load_agent(agent_dir)
    today = verified_date or utc_today()
    profile.setdefault("onboarding", {})["browser_verified"] = True
    profile["avatar"].setdefault("pose_spec", {})["pose_verified"] = bool(pose_verified)
    profile["avatar"]["pose_spec"]["verified_url"] = verified_url.strip()
    profile["avatar"]["pose_spec"]["verified_at"] = today
    save_agent(agent_dir, profile, achievements, weekly_reviews, updated_date=today)
    return {
        "browser_verified": True,
        "pose_verified": bool(pose_verified),
        "verified_url": verified_url.strip(),
        "verified_at": today,
    }


def add_milestone(
    agent_dir: Path,
    *,
    milestone_id: str,
    name: str,
    category: str,
    description: str,
    completion_criteria: str,
    xp_reward: int | str = "significant",
    status: str = "in_progress",
    criteria_checklist: list[dict[str, Any]] | None = None,
    progress_percent: float | None = None,
    progress_basis: str | None = None,
    evidence: str | None = None,
    date_started: str | None = None,
    date_completed: str | None = None,
    unlocks: dict[str, Any] | None = None,
    dedup_key: str | None = None,
) -> dict[str, Any]:
    """Add a milestone or achievement with anti-XP-farming and evidence guards."""
    profile, achievements, weekly_reviews = load_agent(agent_dir)

    if status not in VALID_STATUSES:
        raise PokedexError(f"Invalid status {status!r}. Choose one of: {', '.join(VALID_STATUSES)}")

    if isinstance(xp_reward, str):
        tier = xp_reward.strip().lower()
        if tier not in XP_TIERS:
            raise PokedexError(f"Unknown XP tier {xp_reward!r}. Use {', '.join(XP_TIERS)} or a positive integer.")
        reward_int = XP_TIERS[tier]
        reward_tier = tier
    else:
        reward_int = int(xp_reward)
        reward_tier = next((k for k, v in XP_TIERS.items() if v == reward_int), "custom")

    if reward_int <= 0:
        raise PokedexError("XP reward must be a positive integer. Zero or negative XP rewards are forbidden.")

    # Enforce user-selected difficulty mode (e.g., hardcore = big milestones only)
    diff_mode = profile["progression"].get("difficulty_mode", "balanced")
    if diff_mode == "hardcore" and reward_int < XP_TIERS["major"]:
        raise PokedexError(
            f"Difficulty mode is 'hardcore' (big milestones only). XP reward {reward_int} is below "
            f"the minimum major threshold ({XP_TIERS['major']} XP). Record smaller tasks as notes or switch difficulty."
        )

    # Duplicate ID guard
    if any(item["id"] == milestone_id for item in achievements["items"]):
        raise PokedexError(f"Duplicate milestone ID: {milestone_id!r}")

    # Anti-XP-farming: dedup_key guard
    computed_dedup = dedup_key or (
        _evidence_fingerprint(name, evidence) if evidence else None
    )
    if computed_dedup:
        for existing in achievements["items"]:
            if existing.get("dedup_key") == computed_dedup:
                raise PokedexError(
                    f"Duplicate accomplishment detected (dedup_key={computed_dedup!r} matches {existing['id']!r}). "
                    "Do not split or duplicate one accomplishment to farm XP."
                )

    # Evidence-first guard
    ev_clean = (evidence or "").strip()
    if status in ("completed", "verified") and not ev_clean:
        raise PokedexError(
            f"Cannot record {milestone_id!r} as {status!r} without evidence. Provide verifiable evidence first."
        )

    # Truthful progress bar guard
    checklist = criteria_checklist or []
    if status in ("completed", "verified"):
        pct: float | None = 100.0
        basis = progress_basis or "All completion criteria verified with evidence."
    elif checklist:
        done = sum(1 for c in checklist if c.get("done"))
        total = len(checklist)
        pct = round((done / total) * 100.0, 1) if total > 0 else None
        basis = progress_basis or f"{done} of {total} criteria completed."
    elif progress_percent is not None:
        if not (0 <= float(progress_percent) <= 100):
            raise PokedexError("progress_percent must be between 0 and 100.")
        if not progress_basis:
            raise PokedexError(
                "progress_basis is required when setting a numeric progress_percent without a criteria_checklist. "
                "Never assign arbitrary percentages."
            )
        pct = round(float(progress_percent), 1)
        basis = progress_basis
    else:
        pct = None
        basis = progress_basis or "Unmeasured checklist milestone."

    started = date_started or utc_today()
    completed = date_completed or (utc_today() if status in ("completed", "verified") else None)

    record: dict[str, Any] = {
        "id": milestone_id,
        "name": name.strip(),
        "category": category.strip(),
        "description": description.strip(),
        "completion_criteria": completion_criteria.strip(),
        "status": status,
        "progress_percent": pct,
        "progress_basis": basis,
        "criteria_checklist": checklist,
        "evidence": ev_clean or None,
        "dedup_key": computed_dedup,
        "date_started": started,
        "date_completed": completed,
        "xp_reward": reward_int,
        "xp_tier": reward_tier,
        "unlocks": unlocks or {},
    }

    if category.strip() not in achievements["categories"]:
        achievements["categories"].append(category.strip())

    achievements["items"].append(record)
    sync_progression(profile, achievements)
    save_agent(agent_dir, profile, achievements, weekly_reviews, updated_date=completed or started)
    return record


def update_milestone_progress(
    agent_dir: Path,
    milestone_id: str,
    *,
    criteria_checklist: list[dict[str, Any]] | None = None,
    progress_percent: float | None = None,
    progress_basis: str | None = None,
    evidence: str | None = None,
    updated_date: str | None = None,
) -> dict[str, Any]:
    """Update partial progress on an active milestone without awarding XP prematurely."""
    profile, achievements, weekly_reviews = load_agent(agent_dir)
    target = next((i for i in achievements["items"] if i["id"] == milestone_id), None)
    if not target:
        raise PokedexError(f"Milestone {milestone_id!r} not found.")
    if target["status"] in ("completed", "verified"):
        raise PokedexError(f"Milestone {milestone_id!r} is already {target['status']!r}.")

    if criteria_checklist is not None:
        target["criteria_checklist"] = criteria_checklist
        done = sum(1 for c in criteria_checklist if c.get("done"))
        total = len(criteria_checklist)
        target["progress_percent"] = round((done / total) * 100.0, 1) if total > 0 else None
        target["progress_basis"] = progress_basis or f"{done} of {total} criteria completed."
    elif progress_percent is not None:
        if not (0 <= float(progress_percent) <= 100):
            raise PokedexError("progress_percent must be between 0 and 100.")
        if not progress_basis:
            raise PokedexError("progress_basis is required for explainable numeric progress.")
        target["progress_percent"] = round(float(progress_percent), 1)
        target["progress_basis"] = progress_basis

    if evidence:
        target["evidence"] = evidence.strip()
    target["status"] = "in_progress"
    target["last_progress_date"] = updated_date or utc_today()

    # Do NOT award XP until completed/verified.
    sync_progression(profile, achievements)
    save_agent(agent_dir, profile, achievements, weekly_reviews, updated_date=updated_date or utc_today())
    return target


def complete_milestone(
    agent_dir: Path,
    milestone_id: str,
    *,
    evidence: str,
    verified: bool = True,
    date_completed: str | None = None,
) -> dict[str, Any]:
    """Complete/verify a milestone, require evidence, award XP, and apply declared ability/badge unlocks."""
    ev_clean = (evidence or "").strip()
    if not ev_clean:
        raise PokedexError("Cannot complete a milestone without verifiable evidence.")

    profile, achievements, weekly_reviews = load_agent(agent_dir)
    target = next((i for i in achievements["items"] if i["id"] == milestone_id), None)
    if not target:
        raise PokedexError(f"Milestone {milestone_id!r} not found.")
    if target["status"] in ("completed", "verified"):
        raise PokedexError(f"Milestone {milestone_id!r} is already completed/verified. Cannot award XP twice.")

    dedup = target.get("dedup_key") or _evidence_fingerprint(target["name"], ev_clean)
    for other in achievements["items"]:
        if other["id"] != milestone_id and other.get("dedup_key") == dedup:
            raise PokedexError(
                f"Evidence fingerprint matches existing achievement {other['id']!r}. Refusing duplicate XP."
            )

    prev_level = profile["progression"]["level"]
    done_date = date_completed or utc_today()
    target["status"] = "verified" if verified else "completed"
    target["evidence"] = ev_clean
    target["dedup_key"] = dedup
    target["progress_percent"] = 100.0
    target["progress_basis"] = "All completion criteria verified with evidence."
    if target.get("criteria_checklist"):
        for c in target["criteria_checklist"]:
            c["done"] = True
    target["date_completed"] = done_date

    # Apply non-evolution unlocks (abilities, badges). Evolution & cosmetics ALWAYS require approval!
    unlocks = target.get("unlocks") or {}
    if unlocks.get("badge"):
        badge = dict(unlocks["badge"])
        badge.setdefault("date_earned", done_date)
        badge.setdefault("source_milestone_id", milestone_id)
        if not any(b.get("name") == badge.get("name") for b in profile["badges"]):
            profile["badges"].append(badge)

    if unlocks.get("ability"):
        ab = unlocks["ability"]
        record_ability_on_profile(
            profile,
            name=ab["name"],
            meaning=ab["meaning"],
            evidence=ev_clean,
            confidence=ab.get("confidence", "emerging"),
            date_unlocked=done_date,
        )

    level_info = sync_progression(profile, achievements)
    evo_status = check_evolution_eligibility(profile, achievements)
    save_agent(agent_dir, profile, achievements, weekly_reviews, updated_date=done_date)

    return {
        "milestone": target,
        "xp_awarded": target["xp_reward"],
        "previous_level": prev_level,
        "new_level": level_info["level"],
        "level_info": level_info,
        "evolution_status": evo_status,
    }


def record_ability_on_profile(
    profile: dict[str, Any],
    *,
    name: str,
    meaning: str,
    evidence: str,
    confidence: str = "emerging",
    date_unlocked: str | None = None,
) -> dict[str, Any]:
    if confidence not in VALID_CONFIDENCE:
        raise PokedexError(f"Invalid confidence {confidence!r}. Choose one of: {', '.join(VALID_CONFIDENCE)}")
    if not evidence.strip():
        raise PokedexError("Abilities require concrete evidence of demonstration.")

    today = date_unlocked or utc_today()
    for existing in profile["abilities"]:
        if existing["name"].lower() == name.strip().lower():
            existing["confidence"] = confidence
            if evidence.strip() not in existing["evidence"]:
                existing["evidence"].append(evidence.strip())
            existing["last_updated"] = today
            return existing

    entry = {
        "name": name.strip(),
        "meaning": meaning.strip(),
        "evidence": [evidence.strip()],
        "date_unlocked": today,
        "last_updated": today,
        "confidence": confidence,
    }
    profile["abilities"].append(entry)
    return entry


def add_ability(
    agent_dir: Path,
    *,
    name: str,
    meaning: str,
    evidence: str,
    confidence: str = "emerging",
    date_unlocked: str | None = None,
) -> dict[str, Any]:
    profile, achievements, weekly_reviews = load_agent(agent_dir)
    entry = record_ability_on_profile(
        profile,
        name=name,
        meaning=meaning,
        evidence=evidence,
        confidence=confidence,
        date_unlocked=date_unlocked,
    )
    save_agent(agent_dir, profile, achievements, weekly_reviews, updated_date=date_unlocked or utc_today())
    return entry


def record_learning_or_trust_note(
    agent_dir: Path,
    *,
    note_type: str,
    summary: str,
    corrective_action: str,
    date_recorded: str | None = None,
) -> dict[str, Any]:
    """Record reliability lessons or trust issues without ever deducting XP."""
    if note_type not in ("learning_opportunity", "trust_issue"):
        raise PokedexError("note_type must be 'learning_opportunity' or 'trust_issue'.")
    profile, achievements, weekly_reviews = load_agent(agent_dir)
    entry = {
        "type": note_type,
        "date": date_recorded or utc_today(),
        "summary": summary.strip(),
        "corrective_action": corrective_action.strip(),
        "xp_deducted": 0,
    }
    profile.setdefault("learning_and_trust_log", []).append(entry)
    save_agent(agent_dir, profile, achievements, weekly_reviews, updated_date=entry["date"])
    return entry


def check_evolution_eligibility(profile: dict[str, Any], achievements: dict[str, Any]) -> dict[str, Any]:
    """Check whether the agent qualifies for a canonical evolution without ever auto-evolving."""
    evo = profile["evolution"]
    if not evo.get("chain_verified"):
        return {
            "eligible": False,
            "reason": "Evolution chain is not verified yet. Verify against an official Pokédex source before evolving.",
            "can_evolve": evo.get("can_evolve"),
            "options": [],
            "requires_user_approval": True,
        }

    if evo.get("can_evolve") is False or not evo.get("next_evolutions"):
        return {
            "eligible": False,
            "reason": f"{profile['avatar']['species']} cannot evolve further. Pursue mastery milestones instead.",
            "can_evolve": False,
            "options": [],
            "mastery_milestones": evo.get("mastery_milestones", []),
            "requires_user_approval": False,
        }

    level = profile["progression"]["level"]
    diff_mode = profile["progression"].get("difficulty_mode", "balanced")
    diff_rules = profile["progression"].get("difficulty_rules") or get_difficulty_rules(diff_mode)
    lvl_mult = float(diff_rules.get("min_level_multiplier", 1.0))
    diff_min_ach = int(diff_rules.get("min_achievements_for_evolution", 0))
    require_major = bool(diff_rules.get("require_major_for_evolution", False))

    completed = [i for i in achievements.get("items", []) if i.get("status") in ("completed", "verified")]
    completed_count = len(completed)
    major_completed_count = sum(1 for i in completed if int(i.get("xp_reward", 0)) >= XP_TIERS["major"])
    distinct_categories = {i.get("category") for i in completed if i.get("category")}

    eligible_options = []
    blockers = []
    for option in evo["next_evolutions"]:
        base_min_level = int(option.get("min_level", 1))
        min_level = max(1, int(math.ceil(base_min_level * lvl_mult))) if diff_mode != "balanced" else base_min_level
        opt_min_ach = int(option.get("min_completed_achievements", 0))
        min_ach = max(opt_min_ach, diff_min_ach) if diff_mode == "hardcore" else (
            min(opt_min_ach, diff_min_ach) if (diff_mode == "casual" and opt_min_ach > 0) else opt_min_ach
        )
        missing = []
        if level < min_level:
            missing.append(f"Reach Level {min_level} (currently Level {level}; difficulty: {diff_mode})")
        if completed_count < min_ach:
            missing.append(f"Complete {min_ach} verified achievements (currently {completed_count})")
        if require_major and major_completed_count < 1:
            missing.append("Complete at least 1 major/exceptional milestone (hardcore mode)")
        if completed_count == 0 and min_ach == 0:
            missing.append("Complete at least 1 verified meaningful milestone")

        if not missing:
            eligible_options.append(option)
        else:
            blockers.append({"to": option["to_name"], "missing": missing})

    return {
        "eligible": bool(eligible_options),
        "can_evolve": True,
        "difficulty_mode": diff_mode,
        "options": eligible_options,
        "is_branching": len(evo["next_evolutions"]) > 1,
        "blockers": blockers,
        "completed_achievements": completed_count,
        "major_achievements": major_completed_count,
        "distinct_categories": sorted(distinct_categories),
        "requires_user_approval": True,
    }


def queue_evolution_approval(agent_dir: Path, *, suggested_date: str | None = None) -> dict[str, Any]:
    """Queue a pending evolution approval request (never evolves automatically)."""
    profile, achievements, weekly_reviews = load_agent(agent_dir)
    status = check_evolution_eligibility(profile, achievements)
    if not status["eligible"]:
        raise PokedexError(f"Agent is not eligible to evolve yet: {status.get('reason') or status.get('blockers')}")

    today = suggested_date or utc_today()
    request = {
        "type": "evolution",
        "status": "pending",
        "from_species": profile["avatar"]["species"],
        "from_slug": profile["avatar"]["slug"],
        "options": [{"to": o["to"], "to_name": o["to_name"], "canonical_condition": o["canonical_condition"]} for o in status["options"]],
        "is_branching": status["is_branching"],
        "requested_at": today,
        "approved_by": None,
        "approved_at": None,
        "selected_target": None,
    }
    profile["evolution"]["pending_evolution_approval"] = request
    save_agent(agent_dir, profile, achievements, weekly_reviews, updated_date=today)
    return request


def approve_evolution(
    agent_dir: Path,
    *,
    target_slug: str,
    approved_by: str,
    note: str = "",
    approved_date: str | None = None,
) -> dict[str, Any]:
    """Execute a canonical evolution strictly after explicit user approval."""
    if not approved_by.strip():
        raise PokedexError("Explicit approver name/confirmation (approved_by) is required to evolve.")

    profile, achievements, weekly_reviews = load_agent(agent_dir)
    status = check_evolution_eligibility(profile, achievements)
    if not status["eligible"]:
        raise PokedexError("Cannot approve evolution: eligibility conditions are not met.")

    allowed_targets = {o["to"]: o for o in status["options"]}
    norm_target = normalize_species_key(target_slug)
    if norm_target not in allowed_targets:
        raise PokedexError(
            f"Target {target_slug!r} is not a valid canonical evolution for {profile['avatar']['species']}. "
            f"Allowed: {', '.join(allowed_targets)}"
        )

    new_species = resolve_species(norm_target)
    today = approved_date or utc_today()
    old_name = profile["avatar"]["species"]
    old_slug = profile["avatar"]["slug"]
    old_shiny = bool(profile["cosmetics"]["active"].get("variant") == "shiny")

    # Update immutable base avatar to the evolved official species (preserving shiny status if approved previously).
    new_portraits = _build_portrait_styles(new_species)
    profile["avatar"].update(
        {
            "species": new_species["name"],
            "slug": new_species["slug"],
            "dex_number": new_species.get("dex_number"),
            "form": new_species.get("form", "Standard"),
            "types": new_species.get("types", []),
            "category": new_species.get("category"),
            "canonical_abilities": new_species.get("canonical_abilities", []),
            "accent_color": new_species.get("accent_color", profile["avatar"]["accent_color"]),
            "official_page_url": new_species.get("official_page_url"),
            "official_artwork_url": new_species.get("official_artwork_url"),
            "artwork_source_name": new_species.get("artwork_source_name"),
            "accessed_date": new_species.get("accessed_date") or today,
            "shiny_reference": new_species.get("shiny"),
            "portrait_styles": new_portraits,
            "active_portrait_id": new_portraits[0]["id"] if new_portraits else None,
        }
    )
    if "muse_space" in profile:
        profile["muse_space"]["title"] = f"{profile['agent']['name']}'s Pokédex — {new_species['name']}"

    profile["evolution"]["current_stage"] = new_species.get("evolution_stage")
    profile["evolution"]["can_evolve"] = new_species.get("can_evolve")
    profile["evolution"]["next_evolutions"] = new_species.get("next_evolutions", [])
    profile["evolution"]["special_forms"] = new_species.get("special_forms", [])
    profile["evolution"]["mastery_milestones"] = new_species.get("mastery_milestones", [])
    profile["evolution"]["pending_evolution_approval"] = None
    profile["evolution"]["history"].append(
        {
            "event": "evolved",
            "date": today,
            "from_species": old_name,
            "from_slug": old_slug,
            "species": new_species["name"],
            "slug": new_species["slug"],
            "dex_number": new_species.get("dex_number"),
            "canonical_condition": allowed_targets[norm_target]["canonical_condition"],
            "approved_by": approved_by.strip(),
            "shiny_retained": old_shiny,
            "note": note.strip() or f"Evolved from {old_name} into {new_species['name']} with user approval.",
        }
    )

    save_agent(agent_dir, profile, achievements, weekly_reviews, updated_date=today)
    return profile["evolution"]["history"][-1]


def suggest_cosmetic_makeover(
    profile: dict[str, Any],
    achievements: dict[str, Any],
    *,
    prefer_id: str | None = None,
    suggested_date: str | None = None,
    reason: str | None = None,
) -> dict[str, Any] | None:
    """Propose one optional cosmetic makeover without applying it automatically."""
    catalog = load_cosmetic_catalog()
    today = suggested_date or utc_today()

    already_unlocked = {c["id"] for c in profile["cosmetics"].get("unlocked", [])}
    declined_ids = {
        h["id"] for h in profile["cosmetics"].get("history", []) if h.get("action") == "declined"
    }
    pending_ids = {p["id"] for p in profile["cosmetics"].get("pending_suggestions", [])}
    completed_count = sum(1 for i in achievements.get("items", []) if i.get("status") in ("completed", "verified"))
    shiny_ref = profile["avatar"].get("shiny_reference") or {}

    def eligible(item: dict[str, Any]) -> bool:
        if item["id"] in already_unlocked or item["id"] in pending_ids or item["id"] in declined_ids:
            return False
        if item.get("min_completed_achievements", 0) > completed_count:
            return False
        if item.get("requires_verified_shiny") and not (shiny_ref.get("is_official_shiny") and shiny_ref.get("official_reference_url")):
            return False
        return True

    chosen = None
    if prefer_id:
        match = next((i for i in catalog["items"] if i["id"] == prefer_id), None)
        if not match:
            raise PokedexError(f"Unknown cosmetic item ID: {prefer_id!r}")
        if match.get("requires_verified_shiny") and not (shiny_ref.get("is_official_shiny") and shiny_ref.get("official_reference_url")):
            raise PokedexError("Cannot suggest a shiny variant without a verified official shiny reference.")
        chosen = match
    else:
        for item in catalog["items"]:
            if eligible(item):
                chosen = item
                break

    if not chosen:
        return None

    suggestion: dict[str, Any] = {
        "id": chosen["id"],
        "name": chosen["name"],
        "kind": chosen["kind"],
        "description": chosen["description"],
        "visual_layer": chosen["visual_layer"],
        "css_class": chosen.get("css_class"),
        "badge_label": chosen.get("badge_label"),
        "preserves_base_artwork": True,
        "counts_as_capability_growth": False,
        "requires_user_approval": True,
        "status": "pending",
        "suggested_at": today,
        "reason": reason or "Optional weekly makeover idea celebrating your agent's progress.",
    }

    if chosen["kind"] == "shiny_variant":
        suggestion["shiny_details"] = {
            "species": profile["avatar"]["species"],
            "description": shiny_ref.get("description"),
            "official_reference_url": shiny_ref.get("official_reference_url"),
            "reference_source_name": shiny_ref.get("reference_source_name"),
            "is_official_shiny": True,
            "default_artwork_preserved": profile["avatar"].get("official_artwork_url"),
        }

    return suggestion


def queue_cosmetic_suggestion(
    agent_dir: Path,
    *,
    prefer_id: str | None = None,
    suggested_date: str | None = None,
    reason: str | None = None,
) -> dict[str, Any] | None:
    profile, achievements, weekly_reviews = load_agent(agent_dir)
    suggestion = suggest_cosmetic_makeover(
        profile,
        achievements,
        prefer_id=prefer_id,
        suggested_date=suggested_date,
        reason=reason,
    )
    if not suggestion:
        return None
    if not any(p["id"] == suggestion["id"] for p in profile["cosmetics"]["pending_suggestions"]):
        profile["cosmetics"]["pending_suggestions"].append(suggestion)
    save_agent(agent_dir, profile, achievements, weekly_reviews, updated_date=suggested_date or utc_today())
    return suggestion


def decide_cosmetic(
    agent_dir: Path,
    cosmetic_id: str,
    *,
    decision: str,
    decided_by: str,
    decided_date: str | None = None,
) -> dict[str, Any]:
    """Approve or decline a pending cosmetic suggestion. Standard official avatar always stays default."""
    if decision not in ("approved", "declined"):
        raise PokedexError("decision must be 'approved' or 'declined'.")
    if not decided_by.strip():
        raise PokedexError("decided_by is required.")

    profile, achievements, weekly_reviews = load_agent(agent_dir)
    pending = profile["cosmetics"]["pending_suggestions"]
    match = next((p for p in pending if p["id"] == cosmetic_id), None)
    if not match:
        raise PokedexError(f"No pending cosmetic suggestion with id={cosmetic_id!r}.")

    today = decided_date or utc_today()
    profile["cosmetics"]["pending_suggestions"] = [p for p in pending if p["id"] != cosmetic_id]

    if decision == "approved":
        match["status"] = "applied"
        match["approved_by"] = decided_by.strip()
        match["approved_at"] = today
        profile["cosmetics"]["unlocked"].append(match)
        active = profile["cosmetics"]["active"]
        layer = match.get("visual_layer")
        if layer == "avatar_variant" and match.get("kind") == "shiny_variant":
            if not (match.get("shiny_details", {}).get("is_official_shiny")):
                raise PokedexError("Refusing to apply unverified shiny variant.")
            active["variant"] = "shiny"
        elif layer == "frame":
            active["frame"] = match["css_class"]
        elif layer == "backdrop":
            active["backdrop"] = match["css_class"]
        elif layer == "theme":
            active["theme"] = match["css_class"]
        elif layer == "effect":
            active["effect"] = match["css_class"]
        elif layer == "corner_badge":
            label = match.get("badge_label") or match["name"]
            if label not in active["accessory_badges"]:
                active["accessory_badges"].append(label)
        profile["cosmetics"]["history"].append(
            {"id": cosmetic_id, "name": match["name"], "action": "approved", "by": decided_by.strip(), "date": today}
        )
    else:
        profile["cosmetics"]["history"].append(
            {"id": cosmetic_id, "name": match["name"], "action": "declined", "by": decided_by.strip(), "date": today}
        )

    save_agent(agent_dir, profile, achievements, weekly_reviews, updated_date=today)
    return match


def run_weekly_review(
    agent_dir: Path,
    *,
    review_date: str | None = None,
    prefer_cosmetic_id: str | None = None,
    persist: bool = True,
) -> dict[str, Any]:
    """Review the previous 7 days strictly from verified records without manufacturing growth."""
    profile, achievements, weekly_reviews = load_agent(agent_dir)
    end_d = parse_iso_date(review_date or utc_today())
    start_d = end_d - timedelta(days=6)
    window_start = start_d.isoformat()
    window_end = end_d.isoformat()

    completed_this_week = []
    progressed_this_week = []
    for item in achievements["items"]:
        done_date = item.get("date_completed")
        if item.get("status") in ("completed", "verified") and done_date:
            d = parse_iso_date(done_date)
            if start_d <= d <= end_d:
                completed_this_week.append(item)
        elif item.get("status") == "in_progress":
            prog_date = item.get("last_progress_date") or item.get("date_started")
            if prog_date:
                d = parse_iso_date(prog_date)
                if start_d <= d <= end_d and (item.get("progress_percent") or 0) > 0:
                    progressed_this_week.append(item)

    xp_earned_week = sum(int(i.get("xp_reward", 0)) for i in completed_this_week)

    # Calculate level before this week using XP earned strictly inside the review window
    curve = profile["progression"].get("level_curve", DEFAULT_LEVEL_CURVE)
    current_total_xp = profile["progression"]["total_xp"]
    prev_total_xp = max(profile["progression"].get("starting_baseline_xp", 0), current_total_xp - xp_earned_week)
    prev_level = compute_level_from_xp(prev_total_xp, curve)["level"]
    curr_level = profile["progression"]["level"]

    new_abilities = [
        ab for ab in profile.get("abilities", [])
        if ab.get("date_unlocked") and start_d <= parse_iso_date(ab["date_unlocked"]) <= end_d
    ]
    new_badges = [
        b for b in profile.get("badges", [])
        if b.get("date_earned") and start_d <= parse_iso_date(b["date_earned"]) <= end_d
    ]

    evo_status = check_evolution_eligibility(profile, achievements)
    makeover = suggest_cosmetic_makeover(
        profile,
        achievements,
        prefer_id=prefer_cosmetic_id,
        suggested_date=window_end,
        reason=(
            f"Celebrating verified growth during {window_start} – {window_end}."
            if completed_this_week
            else "Optional visual refresh — strictly cosmetic and requires approval."
        ),
    )

    active_next = [i for i in achievements["items"] if i.get("status") == "in_progress"]
    next_milestone = None
    if active_next:
        active_next.sort(key=lambda x: -(x.get("progress_percent") or 0))
        top = active_next[0]
        next_milestone = f"{top['name']} ({top.get('progress_percent') if top.get('progress_percent') is not None else 'checklist'}% — {top.get('progress_basis')})"
    elif evo_status.get("can_evolve") and evo_status.get("blockers"):
        first_blocker = evo_status["blockers"][0]
        next_milestone = f"Work toward evolving into {first_blocker['to']}: {'; '.join(first_blocker['missing'])}"
    elif evo_status.get("mastery_milestones"):
        next_milestone = evo_status["mastery_milestones"][0]
    else:
        next_milestone = "Define one meaningful, evidence-backed milestone for the coming week."

    meaningful_growth = bool(completed_this_week or progressed_this_week or new_abilities)
    summary_message = (
        f"Verified {len(completed_this_week)} completed milestone(s) (+{xp_earned_week} XP)."
        if completed_this_week
        else (
            f"No milestone completed this week, though {len(progressed_this_week)} active milestone(s) advanced."
            if progressed_this_week
            else "No milestone completed this week. Current progress is unchanged."
        )
    )

    review = {
        "review_date": window_end,
        "window_start": window_start,
        "window_end": window_end,
        "meaningful_growth": meaningful_growth,
        "summary_message": summary_message,
        "agent_name": profile["agent"]["name"],
        "species": profile["avatar"]["species"],
        "form": profile["avatar"].get("form", "Standard"),
        "level_before": prev_level,
        "level_after": curr_level,
        "xp_earned": xp_earned_week,
        "total_xp": current_total_xp,
        "completed_milestones": [
            {"id": i["id"], "name": i["name"], "xp_reward": i["xp_reward"], "evidence": i["evidence"]}
            for i in completed_this_week
        ],
        "progressed_milestones": [
            {
                "id": i["id"],
                "name": i["name"],
                "progress_percent": i.get("progress_percent"),
                "progress_basis": i.get("progress_basis"),
            }
            for i in progressed_this_week
        ],
        "new_abilities": [a["name"] for a in new_abilities],
        "new_badges": [b["name"] for b in new_badges],
        "evolution_check": evo_status,
        "makeover_suggestion": makeover,
        "next_milestone": next_milestone,
    }

    if persist:
        # Replace if same review_date already exists to keep history clean & idempotent.
        weekly_reviews["reviews"] = [r for r in weekly_reviews["reviews"] if r.get("review_date") != window_end]
        weekly_reviews["reviews"].append(review)
        weekly_reviews["reviews"].sort(key=lambda r: r.get("review_date", ""))
        if evo_status["eligible"]:
            profile["evolution"]["pending_evolution_approval"] = {
                "type": "evolution",
                "status": "pending",
                "from_species": profile["avatar"]["species"],
                "from_slug": profile["avatar"]["slug"],
                "options": [
                    {"to": o["to"], "to_name": o["to_name"], "canonical_condition": o["canonical_condition"]}
                    for o in evo_status["options"]
                ],
                "is_branching": evo_status["is_branching"],
                "requested_at": window_end,
            }
        save_agent(agent_dir, profile, achievements, weekly_reviews, updated_date=window_end)

    return review


def validate_profile(agent_dir: Path) -> list[str]:
    """Validate schema, XP integrity, evidence rules, evolution canon, and artwork integrity.

    Returns a list of error strings (empty list means valid).
    """
    errors: list[str] = []
    paths = _agent_paths(agent_dir)
    if not paths["profile"].exists():
        return [f"Missing profile.json in {agent_dir}"]

    try:
        profile, achievements, weekly_reviews = load_agent(agent_dir)
    except Exception as exc:
        return [f"JSON parse/load error: {exc}"]

    if profile.get("schema_version") not in SUPPORTED_SCHEMA_VERSIONS:
        errors.append(f"Unsupported schema_version: {profile.get('schema_version')!r}")

    diff_mode = profile.get("progression", {}).get("difficulty_mode", "balanced")
    if diff_mode not in VALID_DIFFICULTY_MODES:
        errors.append(f"Invalid difficulty_mode: {diff_mode!r}")

    agent = profile.get("agent", {})
    if not agent.get("id") or not SLUG_RE.match(str(agent.get("id", ""))):
        errors.append(f"Invalid agent.id: {agent.get('id')!r}")
    if not agent.get("name"):
        errors.append("Missing agent.name")

    avatar = profile.get("avatar", {})
    if not avatar.get("species"):
        errors.append("Missing avatar.species")
    if avatar.get("bundled_copyrighted_assets") is True:
        errors.append("Copyright integrity violation: bundled_copyrighted_assets must not be true without permission.")
    if avatar.get("official_artwork_url") and not str(avatar["official_artwork_url"]).startswith("https://"):
        errors.append("avatar.official_artwork_url must use https://")
    pose_spec = avatar.get("pose_spec")
    if pose_spec and pose_spec.get("style") != "standing_neutral_camera_facing":
        errors.append(
            f"Unsupported pose_spec.style {pose_spec.get('style')!r}: avatar must use 'standing_neutral_camera_facing'."
        )

    # Verify evolution consistency with catalog when verified
    evo = profile.get("evolution", {})
    catalog = load_species_catalog()["species"]
    slug = avatar.get("slug")
    if evo.get("chain_verified") and slug in catalog:
        cat_entry = catalog[slug]
        if evo.get("can_evolve") != cat_entry.get("can_evolve"):
            errors.append(
                f"Evolution mismatch for {slug}: can_evolve={evo.get('can_evolve')!r} "
                f"does not match canonical catalog ({cat_entry.get('can_evolve')!r})."
            )
        if cat_entry.get("can_evolve") is False and evo.get("next_evolutions"):
            errors.append(f"Invented evolution detected: {slug} cannot evolve further canonically.")

    # Verify achievement integrity & anti-farming guards
    seen_ids: set[str] = set()
    seen_dedup: set[str] = set()
    computed_earned_xp = 0
    for item in achievements.get("items", []):
        mid = item.get("id")
        if not mid:
            errors.append("Achievement missing id.")
            continue
        if mid in seen_ids:
            errors.append(f"Duplicate achievement id: {mid!r}")
        seen_ids.add(mid)

        dk = item.get("dedup_key")
        if dk:
            if dk in seen_dedup:
                errors.append(f"Duplicate dedup_key detected: {dk!r} on {mid!r}")
            seen_dedup.add(dk)

        status = item.get("status")
        if status not in VALID_STATUSES:
            errors.append(f"Invalid status {status!r} on {mid!r}")

        xp = item.get("xp_reward", 0)
        if not isinstance(xp, int) or xp <= 0:
            errors.append(f"xp_reward on {mid!r} must be a positive integer (got {xp!r}).")

        if status in ("completed", "verified"):
            if not (item.get("evidence") or "").strip():
                errors.append(f"Completed/verified achievement {mid!r} is missing evidence.")
            computed_earned_xp += max(0, int(xp)) if isinstance(xp, int) else 0
        elif item.get("progress_percent") is not None:
            pct = item["progress_percent"]
            if not (0 <= pct <= 100):
                errors.append(f"progress_percent out of range [0, 100] on {mid!r}: {pct}")
            if not item.get("criteria_checklist") and not item.get("progress_basis"):
                errors.append(f"Unexplained progress_percent on {mid!r}: provide criteria_checklist or progress_basis.")

    # Verify XP & level math consistency
    prog = profile.get("progression", {})
    baseline = int(prog.get("starting_baseline_xp", 0))
    expected_total = baseline + computed_earned_xp
    if int(prog.get("total_xp", -1)) != expected_total:
        errors.append(
            f"XP integrity mismatch: profile total_xp={prog.get('total_xp')} "
            f"but baseline({baseline}) + earned({computed_earned_xp}) = {expected_total}."
        )
    level_calc = compute_level_from_xp(expected_total, prog.get("level_curve"))
    if int(prog.get("level", -1)) != level_calc["level"]:
        errors.append(
            f"Level mismatch: profile level={prog.get('level')} but XP {expected_total} computes to level {level_calc['level']}."
        )

    # Verify abilities have evidence
    for ab in profile.get("abilities", []):
        if ab.get("confidence") not in VALID_CONFIDENCE:
            errors.append(f"Invalid ability confidence {ab.get('confidence')!r} on {ab.get('name')!r}")
        if not ab.get("evidence"):
            errors.append(f"Ability {ab.get('name')!r} is missing demonstration evidence.")

    # Verify shiny cosmetic integrity
    active_cos = profile.get("cosmetics", {}).get("active", {})
    if active_cos.get("variant") == "shiny":
        sref = avatar.get("shiny_reference") or {}
        if not sref.get("is_official_shiny") or not sref.get("official_reference_url"):
            errors.append("Active shiny variant lacks a verified official shiny reference.")

    # Verify agent_id isolation across files
    aid = agent.get("id")
    if achievements.get("agent_id") != aid:
        errors.append(f"achievements.json agent_id mismatch ({achievements.get('agent_id')!r} != {aid!r})")
    if weekly_reviews.get("agent_id") != aid:
        errors.append(f"weekly-reviews.json agent_id mismatch ({weekly_reviews.get('agent_id')!r} != {aid!r})")

    return errors


def export_profile(agent_dir: Path, output_path: Path) -> dict[str, Any]:
    """Export an agent's complete portable Pokédex bundle with SHA-256 integrity manifest."""
    profile, achievements, weekly_reviews = load_agent(agent_dir)
    validation_errors = validate_profile(agent_dir)
    if validation_errors:
        raise PokedexError("Refusing to export invalid profile:\n- " + "\n- ".join(validation_errors))

    payload_data = {
        "profile": profile,
        "achievements": achievements,
        "weekly_reviews": weekly_reviews,
    }
    canonical_bytes = json.dumps(payload_data, sort_keys=True, ensure_ascii=False).encode("utf-8")
    checksum = hashlib.sha256(canonical_bytes).hexdigest()

    bundle = {
        "export_format": "pokemon-growth-portable-bundle",
        "schema_version": SCHEMA_VERSION,
        "exported_at": utc_now_iso(),
        "agent_id": profile["agent"]["id"],
        "species": profile["avatar"]["species"],
        "manifest": {
            "sha256": checksum,
            "achievement_count": len(achievements.get("items", [])),
            "weekly_review_count": len(weekly_reviews.get("reviews", [])),
            "includes_private_logs": False,
            "includes_copyrighted_assets": False,
        },
        "data": payload_data,
    }
    save_json(output_path, bundle)
    return bundle


def verify_export_bundle(bundle_path: Path) -> bool:
    """Verify SHA-256 integrity checksum of an exported Pokédex bundle."""
    bundle = load_json(bundle_path)
    if bundle.get("export_format") != "pokemon-growth-portable-bundle":
        raise PokedexError("Not a valid pokemon-growth portable bundle.")
    canonical_bytes = json.dumps(bundle["data"], sort_keys=True, ensure_ascii=False).encode("utf-8")
    actual = hashlib.sha256(canonical_bytes).hexdigest()
    expected = bundle.get("manifest", {}).get("sha256")
    return actual == expected
