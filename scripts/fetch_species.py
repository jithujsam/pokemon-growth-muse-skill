#!/usr/bin/env python3
"""Build a verified Pokémon species JSON entry from PokéAPI (stdlib only).

Allows any Meta Muse user to select *any* official Pokémon species without
hand-writing custom species JSON. Uses only Python 3 standard library.

Strict artwork integrity:
- Standard artwork links to official pokemon.com Pokédex assets.
- Official shiny artwork links to Pokémon HOME shiny renders via
  PokeAPI/sprites (`other/home/shiny/{dex}.png`) — never custom fan
  recolours from `other/official-artwork/shiny/`.
- Evolution chains are extracted directly from PokéAPI's canonical
  `evolution-chain` endpoint and never invented.
"""

from __future__ import annotations

import argparse
import json
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

POKEAPI_BASE = "https://pokeapi.co/api/v2"
USER_AGENT = "pokemon-growth-muse-skill/1.2.0 (educational fan-made skill)"


def _utc_today() -> str:
    return datetime.now(timezone.utc).date().isoformat()


def _fetch_json(url: str) -> dict[str, Any]:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        raise RuntimeError(f"PokéAPI returned HTTP {exc.code} for {url}") from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(f"Network error fetching {url}: {exc.reason}") from exc


def _format_condition(detail: dict[str, Any]) -> tuple[str, str, int | None]:
    trigger = (detail.get("trigger") or {}).get("name") or "special"
    if detail.get("min_level"):
        lvl = int(detail["min_level"])
        return "level", f"Level {lvl}", lvl
    if detail.get("item"):
        item_name = detail["item"]["name"].replace("-", " ").title()
        return "item", f"Use {item_name}", None
    if detail.get("min_happiness"):
        time_of_day = detail.get("time_of_day")
        cond = f"High Friendship ({time_of_day})" if time_of_day else "High Friendship"
        return ("friendship_time" if time_of_day else "friendship"), cond, None
    if detail.get("known_move_type"):
        tname = detail["known_move_type"]["name"].title()
        return "friendship_move", f"Know a {tname}-type move", None
    if trigger == "trade":
        held = (detail.get("held_item") or {}).get("name")
        cond = f"Trade holding {held.replace('-', ' ').title()}" if held else "Trade"
        return "trade", cond, None
    return trigger, trigger.replace("-", " ").title(), None


def _find_node(node: dict[str, Any], target_slug: str, stage: int = 1) -> tuple[dict[str, Any] | None, int]:
    species_name = (node.get("species") or {}).get("name", "")
    if species_name == target_slug:
        return node, stage
    for child in node.get("evolves_to") or []:
        found, found_stage = _find_node(child, target_slug, stage + 1)
        if found is not None:
            return found, found_stage
    return None, stage


def _species_id_from_url(url: str) -> int | None:
    parts = [p for p in url.rstrip("/").split("/") if p]
    if parts and parts[-1].isdigit():
        return int(parts[-1])
    return None


def build_species_entry_from_pokeapi(species_slug: str) -> dict[str, Any]:
    """Fetch canonical metadata from PokéAPI and return a catalog-compatible dict."""
    slug = species_slug.strip().lower().replace(" ", "-")
    pokemon = _fetch_json(f"{POKEAPI_BASE}/pokemon/{slug}")
    species = _fetch_json(f"{POKEAPI_BASE}/pokemon-species/{pokemon['species']['name']}")

    dex_num = int(species["id"])
    species_name = species["name"].replace("-", " ").title()
    types = [t["type"]["name"].title() for t in sorted(pokemon.get("types", []), key=lambda x: x["slot"])]

    genus = next(
        (g["genus"] for g in species.get("genera", []) if (g.get("language") or {}).get("name") == "en"),
        "Pokémon",
    )
    abilities = [
        a["ability"]["name"].replace("-", " ").title()
        for a in pokemon.get("abilities", [])
        if not a.get("is_hidden")
    ]
    hidden_ability = next(
        (a["ability"]["name"].replace("-", " ").title() for a in pokemon.get("abilities", []) if a.get("is_hidden")),
        None,
    )

    evo_chain_url = (species.get("evolution_chain") or {}).get("url")
    next_evolutions: list[dict[str, Any]] = []
    stage_num = 1
    if evo_chain_url:
        evo_data = _fetch_json(evo_chain_url)
        node, stage_num = _find_node(evo_data.get("chain", {}), species["name"])
        if node:
            for child in node.get("evolves_to") or []:
                to_slug = child["species"]["name"]
                to_dex = _species_id_from_url(child["species"]["url"])
                details = (child.get("evolution_details") or [{}])[0]
                trig, cond, min_lvl = _format_condition(details)
                next_evolutions.append(
                    {
                        "to": to_slug,
                        "to_name": to_slug.replace("-", " ").title(),
                        "to_dex_number": to_dex,
                        "trigger": trig,
                        "canonical_condition": cond,
                        "min_level": min_lvl or 12,
                        "recommended_agent_criteria": [
                            f"Reach Level {min_lvl or 12} through verified meaningful milestones",
                            "Complete at least 3 verified achievements across 2 or more categories",
                            "Obtain explicit user approval before evolving",
                        ],
                    }
                )

    today = _utc_today()
    return {
        "dex_number": dex_num,
        "slug": species["name"],
        "name": species_name,
        "form": "Standard",
        "types": types,
        "category": genus,
        "canonical_abilities": abilities,
        "hidden_ability": hidden_ability,
        "evolution_family": f"{species['name']}-family",
        "evolution_stage": stage_num,
        "can_evolve": bool(next_evolutions),
        "official_page_url": f"https://www.pokemon.com/us/pokedex/{species['name']}",
        "official_artwork_url": f"https://www.pokemon.com/static-assets/content-assets/cms2/img/pokedex/full/{dex_num:03d}.png",
        "artwork_source_name": "Official Pokémon Pokédex (pokemon.com)",
        "shiny": {
            "description": f"Official {species_name} shiny palette — verify against the linked Pokémon HOME reference.",
            "official_reference_url": f"https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/other/home/shiny/{dex_num}.png",
            "reference_source_name": "Pokémon HOME shiny render via PokéAPI/sprites",
            "is_official_shiny": True,
            "info_url": f"https://bulbapedia.bulbagarden.net/wiki/{species_name.replace(' ', '_')}_(Pok%C3%A9mon)",
        },
        "verified_source": f"https://pokeapi.co/api/v2/pokemon-species/{species['name']}",
        "accessed_date": today,
        "special_forms": [],
        "next_evolutions": next_evolutions,
        "mastery_milestones": (
            [f"{species_name} Mastery Ribbon: Complete 5 verified high-impact milestones"]
            if not next_evolutions
            else []
        ),
        "accent_color": "#5B7DB1",
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Fetch a verified official Pokémon species JSON entry from PokéAPI (stdlib only)."
    )
    parser.add_argument("species", help="Pokémon name or slug (e.g., lucario, gardevoir, gengar)")
    parser.add_argument("--out", type=Path, required=True, help="Output JSON file path")
    args = parser.parse_args(argv)

    entry = build_species_entry_from_pokeapi(args.species)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(entry, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Wrote verified species entry for {entry['name']} (#{entry['dex_number']:04d}) to {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
