"""Render human-readable Markdown and game-inspired HTML Pokédex views.

Pure Python standard library. No copyrighted Pokémon artwork is bundled:
standard artwork links to official pokemon.com assets and verified shiny
renders link to Pokémon HOME sprites via PokéAPI/sprites, with an accessible
neutral Pokéball placeholder SVG if rendered offline.
"""

from __future__ import annotations

import html
from pathlib import Path
from typing import Any

from pokedex_core import (
    _agent_paths,
    build_space_manifest,
    check_evolution_eligibility,
    compute_look_inventory,
    load_agent,
    load_species_catalog,
    save_json,
)

TYPE_COLORS = {
    "Normal": "#9DA0AA",
    "Fire": "#EE8130",
    "Water": "#4E90E8",
    "Electric": "#E6B800",
    "Grass": "#5CB85C",
    "Ice": "#5AC2D6",
    "Fighting": "#C22E28",
    "Poison": "#A33EA1",
    "Ground": "#D4A753",
    "Flying": "#849CE6",
    "Psychic": "#E85B8E",
    "Bug": "#9CB31C",
    "Rock": "#B6A136",
    "Ghost": "#735797",
    "Dragon": "#6F35FC",
    "Dark": "#5A504C",
    "Steel": "#8E9DB5",
    "Fairy": "#E283B0",
}

STATUS_LABELS = {
    "locked": "LOCKED",
    "in_progress": "IN PROGRESS",
    "completed": "COMPLETED",
    "verified": "VERIFIED",
}


def _e(value: Any) -> str:
    return html.escape("" if value is None else str(value), quote=True)


def _dex_badge(dex_number: int | None) -> str:
    if dex_number is None:
        return "#----"
    return f"#{int(dex_number):04d}"


def _ascii_bar(pct: float | None, width: int = 20) -> str:
    if pct is None:
        return "[checklist — unmeasured]"
    clamped = max(0.0, min(100.0, float(pct)))
    filled = int(round((clamped / 100.0) * width))
    return f"[{'█' * filled}{'░' * (width - filled)}] {clamped:.1f}%"


def render_weekly_report_md(review: dict[str, Any]) -> str:
    """Format a single weekly review exactly matching SKILL.md."""
    lines = [
        f"# Weekly Pokédex Update — {review['review_date']}",
        "",
        f"**Agent:** {review['agent_name']}  ",
        f"**Pokémon:** {review['species']}" + (f" ({review['form']})" if review.get("form") and review["form"] != "Standard" else "") + "  ",
        f"**Level:** {review['level_after']} — {review['total_xp']} XP",
    ]
    if review["level_after"] > review["level_before"]:
        lines.append(f"**Level change:** Level {review['level_before']} → Level {review['level_after']} (+{review['xp_earned']} XP)")
    else:
        lines.append(f"**XP earned this week:** +{review['xp_earned']} XP (window: {review['window_start']} to {review['window_end']})")

    lines.extend(["", "### Growth this week"])
    if review["completed_milestones"]:
        for m in review["completed_milestones"]:
            lines.append(f"- **{m['name']}** (+{m['xp_reward']} XP) — {m['evidence']}")
    else:
        lines.append("- No milestone completed this week. Current progress is unchanged.")

    lines.extend(["", "### Milestones"])
    if review["completed_milestones"] or review["progressed_milestones"]:
        for m in review["completed_milestones"]:
            lines.append(f"- **{m['name']}**: 100% (verified) — {m['evidence']}")
        for m in review["progressed_milestones"]:
            p = f"{m['progress_percent']}%" if m.get("progress_percent") is not None else "checklist"
            lines.append(f"- **{m['name']}**: {p} — {m.get('progress_basis') or 'In progress'}")
    else:
        lines.append("- No active milestone advanced during the past seven days.")

    if review["new_abilities"] or review["new_badges"]:
        lines.extend(["", "### New unlocks"])
        for ab in review["new_abilities"]:
            lines.append(f"- Ability demonstrated: **{ab}**")
        for bg in review["new_badges"]:
            lines.append(f"- Badge earned: **{bg}**")

    lines.extend(["", "### Evolution progress"])
    evo = review.get("evolution_check", {})
    if evo.get("can_evolve") is False:
        lines.append(f"- {review['species']} does not evolve further. Pursuing prestige mastery milestones instead.")
    elif evo.get("eligible"):
        names = ", ".join(o["to_name"] for o in evo.get("options", []))
        lines.append(f"- **Eligible to evolve into: {names}!** Requires explicit user approval before evolving.")
    elif evo.get("blockers"):
        for b in evo["blockers"]:
            lines.append(f"- Next stage **{b['to']}**: {'; '.join(b['missing'])}")
    else:
        lines.append("- Evolution chain not yet verified against an official Pokédex source.")

    lines.extend(["", "### Makeover suggestion"])
    mk = review.get("makeover_suggestion")
    if mk:
        note = f"- **{mk['name']}** ({mk['kind'].replace('_', ' ')}) — {mk['description']}"
        if mk.get("shiny_details", {}).get("official_reference_url"):
            note += f" Official reference: {mk['shiny_details']['official_reference_url']}"
        note += " *(Optional; requires your approval. Standard official artwork remains the default.)*"
        lines.append(note)
    else:
        lines.append("- No new optional cosmetic suggestion this week.")

    lines.extend([
        "",
        "### Next milestone",
        f"- {review['next_milestone']}",
        "",
    ])
    return "\n".join(lines)


def render_weekly_log_md(weekly_reviews: dict[str, Any]) -> str:
    reviews = weekly_reviews.get("reviews", [])
    if not reviews:
        return "# Weekly Pokédex Log\n\nNo weekly reviews recorded yet.\n"
    blocks = [render_weekly_report_md(r) for r in reversed(reviews)]
    return "\n---\n\n".join(blocks)


def render_pokedex_md(profile: dict[str, Any], achievements: dict[str, Any], weekly_reviews: dict[str, Any]) -> str:
    """Render a clean Markdown Pokédex profile suitable for reading directly in Meta Muse."""
    agent = profile["agent"]
    avatar = profile["avatar"]
    prog = profile["progression"]
    evo = profile["evolution"]
    evo_check = check_evolution_eligibility(profile, achievements)
    catalog = load_species_catalog()["species"]

    types_str = " / ".join(avatar.get("types") or ["Unverified"])
    lines = [
        f"# {avatar['species']} Pokédex — {agent['name']}",
        "",
        f"> Fan-made Pokémon-inspired growth profile for Meta Muse. Not affiliated with Meta, Nintendo, Game Freak, Creatures Inc., or The Pokémon Company.",
        "",
        f"- **Agent:** {agent['name']} ({agent.get('role', 'AI Agent')})",
        f"- **Pokémon:** {avatar['species']} {_dex_badge(avatar.get('dex_number'))} ({avatar.get('form', 'Standard')}) — Type: {types_str}",
        f"- **Official Artwork Reference:** {avatar.get('official_artwork_url') or 'Pending verification'} ({avatar.get('artwork_source_name')})",
        f"- **Official Pokédex Page:** {avatar.get('official_page_url') or 'Pending verification'}",
        f"- **Accessed:** {avatar.get('accessed_date') or 'N/A'}",
        f"- **Level:** {prog['level']} — **{prog['total_xp']} XP** (Baseline: {prog.get('starting_baseline_xp', 0)} XP, Earned: {prog.get('earned_xp', 0)} XP)",
        f"- **Next Level:** {_ascii_bar(prog.get('next_level_progress_percent', 0))} ({prog['xp_into_level']}/{prog['xp_for_next_level']} XP)",
        f"- **Active Cosmetic Variant:** {profile['cosmetics']['active'].get('variant', 'standard').title()} *(cosmetics never alter the base species identity or count as growth)*",
        f"- **Last Updated:** {profile['meta']['last_updated']}",
        "",
        "## Evolution Chain",
        "",
    ]

    if evo.get("chain_stages"):
        stage_strs = []
        for stage in evo["chain_stages"]:
            labels = []
            for slug in stage:
                name = catalog[slug]["name"] if slug in catalog else slug.replace("-", " ").title()
                if slug == avatar["slug"]:
                    labels.append(f"**{name} ★**")
                else:
                    labels.append(name)
            stage_strs.append(" / ".join(labels))
        lines.append(" → ".join(stage_strs))
        lines.append("")

    if evo.get("can_evolve") is False:
        lines.append(f"Status: **Does not evolve further.**")
        if evo.get("mastery_milestones"):
            lines.append("")
            lines.append("Prestige Mastery Milestones:")
            for m in evo["mastery_milestones"]:
                lines.append(f"- {m}")
    elif evo_check.get("eligible"):
        names = ", ".join(o["to_name"] for o in evo_check["options"])
        lines.append(f"Status: **Eligible to evolve into {names}** *(pending explicit user approval)*.")
    elif evo_check.get("blockers"):
        lines.append("Next evolution requirements:")
        for b in evo_check["blockers"]:
            lines.append(f"- **{b['to']}**: {'; '.join(b['missing'])}")
    else:
        lines.append("Status: Pending official evolution verification.")

    if evo.get("special_forms"):
        lines.extend(["", "Special forms (transformations, **not** ordinary evolution):"])
        for sf in evo["special_forms"]:
            lines.append(f"- **{sf['name']}** ({sf['form_type']}): {sf['condition']}")

    lines.extend(["", "## Featured Active Milestones", ""])
    active = [i for i in achievements.get("items", []) if i.get("status") == "in_progress"]
    if active:
        for m in active:
            lines.append(f"- **{m['name']}** [`{m['category']}`] — +{m['xp_reward']} XP")
            lines.append(f"  - Progress: {_ascii_bar(m.get('progress_percent'))} ({m.get('progress_basis')})")
            lines.append(f"  - Criteria: {m['completion_criteria']}")
    else:
        lines.append("- No active milestones currently in progress.")

    lines.extend(["", "## Achievement Catalogue", ""])
    items = achievements.get("items", [])
    if items:
        lines.append("| Status | Achievement | Category | Progress | XP | Evidence |")
        lines.append("| --- | --- | --- | --- | --- | --- |")
        for m in items:
            pct = f"{m['progress_percent']}%" if m.get("progress_percent") is not None else "Checklist"
            ev = (m.get("evidence") or "—").replace("|", "/")
            lines.append(f"| `{STATUS_LABELS.get(m['status'], m['status'])}` | **{m['name']}** | {m['category']} | {pct} | +{m['xp_reward']} | {ev} |")
    else:
        lines.append("No achievements recorded yet.")

    lines.extend(["", "## Demonstrated Abilities", ""])
    if profile.get("abilities"):
        for ab in profile["abilities"]:
            lines.append(f"- **{ab['name']}** (`{ab['confidence']}`) — {ab['meaning']} *(Evidence: {'; '.join(ab['evidence'])})*")
    else:
        lines.append("No demonstrated abilities unlocked yet.")

    lines.extend(["", "## Badges & Cosmetics", ""])
    if profile.get("badges"):
        lines.append("**Badges:** " + ", ".join(b["name"] for b in profile["badges"]))
    else:
        lines.append("**Badges:** None earned yet.")
    unlocked_cos = profile["cosmetics"].get("unlocked", [])
    if unlocked_cos:
        lines.append("**Unlocked cosmetics:** " + ", ".join(c["name"] for c in unlocked_cos))
    else:
        lines.append("**Unlocked cosmetics:** Standard official artwork (default)")
    pending_cos = profile["cosmetics"].get("pending_suggestions", [])
    if pending_cos:
        lines.append("**Pending cosmetic approvals:** " + ", ".join(p["name"] for p in pending_cos))

    lines.extend(["", "## Recent Weekly Reviews", ""])
    reviews = weekly_reviews.get("reviews", [])
    if reviews:
        for r in reversed(reviews[-4:]):
            lines.append(f"- **{r['review_date']}** (Lv {r['level_after']}, +{r['xp_earned']} XP): {r['summary_message']}")
    else:
        lines.append("No weekly reviews yet.")

    return "\n".join(lines) + "\n"


def render_pokedex_html(profile: dict[str, Any], achievements: dict[str, Any], weekly_reviews: dict[str, Any]) -> str:
    """Generate a self-contained, game-inspired Pokédex HTML page with zero bundled copyrighted assets."""
    agent = profile["agent"]
    avatar = profile["avatar"]
    prog = profile["progression"]
    evo = profile["evolution"]
    evo_check = check_evolution_eligibility(profile, achievements)
    catalog = load_species_catalog()["species"]
    active_cos = profile["cosmetics"]["active"]

    accent = _e(avatar.get("accent_color") or "#EE8130")
    std_url = avatar.get("official_artwork_url") or ""
    shiny_ref = avatar.get("shiny_reference") or {}
    shiny_url = shiny_ref.get("official_reference_url") if shiny_ref.get("is_official_shiny") else ""
    is_shiny_active = active_cos.get("variant") == "shiny" and bool(shiny_url)
    display_url = shiny_url if is_shiny_active else std_url

    # Build type pills
    type_pills = "".join(
        f'<span class="type-pill" style="--tcol:{TYPE_COLORS.get(t, "#64748B")}">{_e(t)}</span>'
        for t in (avatar.get("types") or ["Unverified"])
    )

    # Active cosmetic chrome classes (strictly separate from base artwork)
    chrome_classes = ["dex-shell"]
    if active_cos.get("theme"):
        chrome_classes.append(_e(active_cos["theme"]))
    stage_classes = ["art-stage"]
    if active_cos.get("backdrop"):
        stage_classes.append(_e(active_cos["backdrop"]))
    if active_cos.get("frame"):
        stage_classes.append(_e(active_cos["frame"]))
    if active_cos.get("effect"):
        stage_classes.append(_e(active_cos["effect"]))

    cos_badges_html = "".join(
        f'<span class="cos-chip">{_e(label)}</span>'
        for label in active_cos.get("accessory_badges", [])
    )

    # Artwork image with accessible neutral Pokéball fallback (never inventing Pokémon anatomy!)
    fallback_svg = (
        '<svg viewBox="0 0 120 120" width="120" height="120" aria-hidden="true" class="pokeball-fallback">'
        '<circle cx="60" cy="60" r="54" fill="#fff" stroke="#1e293b" stroke-width="6"/>'
        '<path d="M6 60a54 54 0 0 1 108 0Z" fill="#e11d48" stroke="#1e293b" stroke-width="6"/>'
        '<rect x="6" y="55" width="108" height="10" fill="#1e293b"/>'
        '<circle cx="60" cy="60" r="18" fill="#fff" stroke="#1e293b" stroke-width="6"/>'
        '<circle cx="60" cy="60" r="7" fill="#e2e8f0" stroke="#1e293b" stroke-width="3"/>'
        '</svg>'
    )
    if display_url:
        art_html = (
            f'<img id="poke-art" src="{_e(display_url)}" '
            f'alt="Official artwork of {_e(avatar["species"])}" loading="lazy" '
            f'onerror="this.style.display=\'none\';this.nextElementSibling.style.display=\'flex\';" />'
            f'<div class="fallback-wrap" style="display:none">{fallback_svg}'
            f'<span>{_e(avatar["species"])} {_e(_dex_badge(avatar.get("dex_number")))}</span></div>'
        )
    else:
        art_html = (
            f'<div class="fallback-wrap" style="display:flex">{fallback_svg}'
            f'<span>Official artwork pending verification</span></div>'
        )

    look_inv = compute_look_inventory(profile)
    diff_mode = prog.get("difficulty_mode", "balanced").upper()
    diff_badge_html = f'<span class="diff-pill diff-{_e(prog.get("difficulty_mode", "balanced"))}">{_e(diff_mode)}</span>'

    # Portrait switcher (neutral standing official portraits + official shiny preview when verified)
    portraits = look_inv.get("portrait_styles", [])
    if len(portraits) > 1:
        btns = []
        for idx, pt in enumerate(portraits):
            is_on = (is_shiny_active and pt.get("is_shiny")) or (not is_shiny_active and idx == 0)
            short = "✨ Shiny" if pt.get("is_shiny") else ("HOME 3D" if "home" in pt.get("id", "") else "Official")
            btns.append(
                f'<button type="button" class="var-btn {"is-on" if is_on else ""}" '
                f'data-src="{_e(pt["url"])}" data-label="{_e(pt["label"])}">{_e(short)}</button>'
            )
        note_text = "Official Shiny Active" if is_shiny_active else "Neutral standing pose · Approval required to save changes"
        shiny_toggle_html = (
            f'<div class="variant-switch" role="group" aria-label="Neutral official portrait styles">'
            f'{"".join(btns)}'
            f'<span class="var-note">{_e(note_text)}</span>'
            f'</div>'
        )
    else:
        shiny_toggle_html = '<div class="variant-switch"><span class="var-note">Calm standing portrait · Approval required to change</span></div>'

    lc = look_inv["counts"]
    look_studio_html = (
        f'<div class="look-stats">'
        f'<div class="look-stat"><strong>{lc["official_portrait_styles"]}</strong><span>Neutral Portraits</span></div>'
        f'<div class="look-stat"><strong>{lc["canonical_forms_including_standard"]}</strong><span>Canonical Forms</span></div>'
        f'<div class="look-stat"><strong>{lc["card_inspired_frames"]}</strong><span>Card Frames</span></div>'
        f'<div class="look-stat"><strong>{lc["environment_backdrops"]}</strong><span>Backdrops</span></div>'
        f'<div class="look-stat"><strong>{lc["official_shiny_variants"]}</strong><span>Official Shiny</span></div>'
        f'<div class="look-stat"><strong>{lc["total_visual_options"]}</strong><span>Total Options</span></div>'
        f'</div>'
        + (
            f'<div class="evo-callout is-final" style="margin-top:12px">{_e(look_inv["single_stage_note"])}</div>'
            if look_inv.get("single_stage_note")
            else '<p class="muted" style="margin:10px 0 0">Card-inspired frames and habitat backdrops rotate strictly as optional cosmetic layers without modifying the official standing Pokémon artwork.</p>'
        )
    )

    # Evolution chain nodes
    evo_stages_html = []
    for idx, stage in enumerate(evo.get("chain_stages") or [[avatar["slug"]]]):
        if idx > 0:
            evo_stages_html.append('<div class="evo-arrow" aria-hidden="true">&#10140;</div>')
        nodes = []
        for slug in stage:
            entry = catalog.get(slug)
            sname = entry["name"] if entry else slug.replace("-", " ").title()
            sdex = _dex_badge(entry["dex_number"]) if entry else "#----"
            simg = entry["official_artwork_url"] if entry else ""
            is_cur = slug == avatar["slug"]
            img_tag = (
                f'<img src="{_e(simg)}" alt="{_e(sname)}" loading="lazy" '
                f'onerror="this.style.display=\'none\';" />'
                if simg else ""
            )
            nodes.append(
                f'<div class="evo-node {"is-current" if is_cur else ""}">'
                f'{img_tag}'
                f'<span class="evo-dex">{_e(sdex)}</span>'
                f'<strong>{_e(sname)}</strong>'
                f'{"<span class=\"evo-tag\">CURRENT</span>" if is_cur else ""}'
                f'</div>'
            )
        cls = "evo-branch-col" if len(stage) > 1 else "evo-single-col"
        evo_stages_html.append(f'<div class="{cls}">{"".join(nodes)}</div>')

    if evo.get("can_evolve") is False:
        evo_status_html = (
            '<div class="evo-callout is-final"><strong>No further evolution.</strong> '
            'This species advances through prestige mastery milestones instead of invented evolutions.</div>'
        )
    elif evo_check.get("eligible"):
        opts = ", ".join(_e(o["to_name"]) for o in evo_check["options"])
        evo_status_html = (
            f'<div class="evo-callout is-ready"><strong>Evolution Ready: {opts}</strong> '
            f'— Awaiting explicit user approval. Evolution never happens automatically.</div>'
        )
    elif evo_check.get("blockers"):
        items = "".join(
            f'<li><strong>{_e(b["to"])}:</strong> {_e("; ".join(b["missing"]))}</li>'
            for b in evo_check["blockers"]
        )
        evo_status_html = f'<ul class="evo-reqs">{items}</ul>'
    else:
        evo_status_html = '<div class="evo-callout">Evolution chain pending official Pokédex verification.</div>'

    if evo.get("special_forms"):
        forms_list = "".join(
            f'<span class="form-chip">{_e(sf["name"])} · {_e(sf["form_type"].replace("_", " "))}</span>'
            for sf in evo["special_forms"]
        )
        evo_status_html += (
            '<div class="special-forms"><span class="muted">Special Forms (not ordinary evolution):</span> '
            f'{forms_list}</div>'
        )

    if evo.get("mastery_milestones"):
        evo_status_html += (
            '<div class="mastery-box"><div class="muted">Prestige Mastery Track</div><ul>'
            + "".join(f"<li>{_e(m)}</li>" for m in evo["mastery_milestones"])
            + "</ul></div>"
        )

    # Featured active milestones
    active_items = [i for i in achievements.get("items", []) if i.get("status") == "in_progress"]
    if active_items:
        active_cards = []
        for m in active_items:
            pct_val = m.get("progress_percent")
            pct_label = f"{pct_val}%" if pct_val is not None else "Checklist"
            bar_val = max(0, min(100, pct_val or 0))
            active_cards.append(
                f'<article class="milestone-card">'
                f'<div class="m-head"><div><span class="cat-tag">{_e(m["category"])}</span>'
                f'<h3>{_e(m["name"])}</h3></div>'
                f'<span class="xp-pill">+{int(m["xp_reward"])} XP</span></div>'
                f'<p class="m-desc">{_e(m["description"])}</p>'
                f'<div class="progress-wrap" role="progressbar" aria-valuenow="{bar_val}" aria-valuemin="0" aria-valuemax="100">'
                f'<div class="progress-fill" style="width:{bar_val}%"></div></div>'
                f'<div class="m-meta"><span><strong>{_e(pct_label)}</strong> — {_e(m.get("progress_basis"))}</span>'
                f'<span class="status-badge st-in_progress">IN PROGRESS</span></div>'
                f'</article>'
            )
        active_html = "".join(active_cards)
    else:
        active_html = '<p class="empty-state">No active milestones yet. Define one meaningful, evidence-backed target to begin.</p>'

    # Achievement cards (all statuses with text badges + filter buttons)
    all_items = achievements.get("items", [])
    if all_items:
        ach_cards = []
        for m in all_items:
            st = m.get("status", "locked")
            pct = m.get("progress_percent")
            pct_str = f"{pct}%" if pct is not None else "Checklist"
            ev_html = f'<p class="ev-line"><strong>Evidence:</strong> {_e(m["evidence"])}</p>' if m.get("evidence") else ""
            ach_cards.append(
                f'<article class="ach-card st-border-{_e(st)}" data-status="{_e(st)}">'
                f'<div class="ach-top"><span class="status-badge st-{_e(st)}">{_e(STATUS_LABELS.get(st, st.upper()))}</span>'
                f'<span class="xp-pill">+{int(m["xp_reward"])} XP</span></div>'
                f'<h4>{_e(m["name"])}</h4>'
                f'<p class="cat-line">{_e(m["category"])} · {_e(pct_str)}</p>'
                f'<p class="ach-desc">{_e(m["description"])}</p>'
                f'{ev_html}'
                f'<p class="criteria-line"><strong>Criteria:</strong> {_e(m["completion_criteria"])}</p>'
                f'</article>'
            )
        ach_html = "".join(ach_cards)
    else:
        ach_html = '<p class="empty-state">No achievements recorded yet.</p>'

    # Abilities
    if profile.get("abilities"):
        ab_html = "".join(
            f'<div class="ability-card">'
            f'<div class="ab-head"><strong>{_e(a["name"])}</strong>'
            f'<span class="conf-badge conf-{_e(a["confidence"])}">{_e(a["confidence"].upper())}</span></div>'
            f'<p>{_e(a["meaning"])}</p>'
            f'<p class="ev-line">Demonstrated: {_e("; ".join(a["evidence"]))}</p>'
            f'</div>'
            for a in profile["abilities"]
        )
    else:
        ab_html = '<p class="empty-state">No demonstrated abilities unlocked yet.</p>'

    # Badges & Cosmetics Gallery
    badges_html = "".join(
        f'<div class="badge-tile"><span class="badge-icon" aria-hidden="true">&#9733;</span>'
        f'<strong>{_e(b["name"])}</strong><span class="muted">{_e(b.get("date_earned", ""))}</span></div>'
        for b in profile.get("badges", [])
    ) or '<p class="empty-state">No badges earned yet.</p>'

    unlocked_cos = profile["cosmetics"].get("unlocked", [])
    cos_html = "".join(
        f'<div class="cos-tile"><strong>{_e(c["name"])}</strong>'
        f'<span class="muted">{_e(c["kind"].replace("_", " "))} · Applied</span></div>'
        for c in unlocked_cos
    ) or '<div class="cos-tile"><strong>Standard Official Artwork</strong><span class="muted">Default — unmodified species design</span></div>'

    pending_cos = profile["cosmetics"].get("pending_suggestions", [])
    if pending_cos:
        cos_html += "".join(
            f'<div class="cos-tile is-pending"><strong>{_e(p["name"])}</strong>'
            f'<span class="status-badge st-in_progress">AWAITING APPROVAL</span></div>'
            for p in pending_cos
        )

    # Weekly growth timeline
    reviews = list(reversed(weekly_reviews.get("reviews", [])))
    if reviews:
        timeline_html = "".join(
            f'<li class="tl-item">'
            f'<div class="tl-dot" aria-hidden="true"></div>'
            f'<div class="tl-body">'
            f'<div class="tl-head"><strong>{_e(r["review_date"])}</strong>'
            f'<span class="xp-pill">+{int(r["xp_earned"])} XP</span>'
            f'<span class="muted">Lv {_e(r["level_before"])} → {_e(r["level_after"])}</span></div>'
            f'<p>{_e(r["summary_message"])}</p>'
            f'<p class="muted">Next: {_e(r["next_milestone"])}</p>'
            f'</div></li>'
            for r in reviews
        )
        timeline_wrap = f'<ol class="timeline">{timeline_html}</ol>'
    else:
        timeline_wrap = '<p class="empty-state">No weekly reviews recorded yet.</p>'

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>{_e(avatar["species"])} Pokédex — {_e(agent["name"])}</title>
<style>
  :root {{
    --dex-red: #cc2936;
    --dex-red-dark: #9e1b27;
    --dex-cream: #f8f5ef;
    --dex-card: #ffffff;
    --dex-ink: #1c2331;
    --dex-muted: #5c667a;
    --dex-line: #e4ded4;
    --accent: {accent};
    --ok: #15803d;
    --warn: #b45309;
    --prog: #1d4ed8;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", sans-serif;
    background: var(--dex-cream);
    color: var(--dex-ink);
    line-height: 1.5;
    padding: 24px 16px 48px;
  }}
  .dex-shell {{
    max-width: 980px;
    margin: 0 auto;
    background: var(--dex-card);
    border: 3px solid #262c3a;
    border-radius: 24px;
    box-shadow: 0 14px 36px rgba(28, 35, 49, 0.14);
    overflow: hidden;
  }}
  .dex-shell.theme-winter-frost {{ background: #f2f8fc; }}
  .dex-topbar {{
    background: linear-gradient(135deg, var(--dex-red), var(--dex-red-dark));
    color: #fff;
    padding: 16px 24px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 16px;
    border-bottom: 4px solid #262c3a;
  }}
  .dex-lights {{ display: flex; align-items: center; gap: 10px; }}
  .lens-big {{
    width: 34px; height: 34px; border-radius: 50%;
    background: radial-gradient(circle at 32% 30%, #93e5ff, #0284c7 65%, #0c4a6e);
    border: 3px solid #f8fafc;
    box-shadow: 0 0 10px rgba(147, 229, 255, 0.65);
  }}
  .lens-sm {{ width: 11px; height: 11px; border-radius: 50%; border: 2px solid #1e293b; }}
  .lens-r {{ background: #fb7185; }} .lens-y {{ background: #fde047; }} .lens-g {{ background: #4ade80; }}
  .dex-title-meta {{ font-size: 0.78rem; letter-spacing: 0.08em; text-transform: uppercase; opacity: 0.92; text-align: right; }}
  .hero {{
    display: grid;
    grid-template-columns: minmax(260px, 340px) 1fr;
    gap: 28px;
    padding: 28px 28px 24px;
    align-items: center;
    border-bottom: 2px dashed var(--dex-line);
  }}
  .art-stage {{
    position: relative;
    background: radial-gradient(circle at 50% 42%, #ffffff 0%, #f1efe9 75%);
    border: 3px solid #262c3a;
    border-radius: 20px;
    padding: 20px;
    min-height: 290px;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    gap: 10px;
  }}
  .art-stage.bg-sunrise-lab {{ background: linear-gradient(160deg, #fff3e0 0%, #ffd8b5 100%); }}
  .art-stage.bg-starlit-route {{ background: radial-gradient(circle at 50% 35%, #2b3a67 0%, #161d36 100%); color: #f8fafc; }}
  .art-stage.bg-coastal-mist {{ background: linear-gradient(180deg, #dbeafe 0%, #bae6fd 60%, #7dd3fc 100%); }}
  .art-stage.bg-meadow-daylight {{ background: linear-gradient(180deg, #e0f2fe 0%, #ecfccb 65%, #bbf7d0 100%); }}
  .art-stage.frame-classic-dex {{ box-shadow: inset 0 0 0 6px #cc2936; }}
  .art-stage.frame-holo {{ box-shadow: 0 0 0 4px #a855f7, 0 0 22px rgba(99, 102, 241, 0.35); }}
  .art-stage.frame-card-classic {{ border: 8px solid #eab308; box-shadow: inset 0 0 0 2px #92400e, 0 8px 20px rgba(15, 23, 42, 0.16); }}
  .art-stage.frame-card-holo {{ border: 8px solid #94a3b8; box-shadow: inset 0 0 0 2px #ffffff, 0 0 24px rgba(56, 189, 248, 0.45); }}
  .art-stage.frame-card-illustration {{ border: 4px solid #334155; box-shadow: 0 12px 26px rgba(15, 23, 42, 0.22); }}
  .art-stage.frame-card-gold {{ border: 8px solid #d4a017; box-shadow: inset 0 0 0 2px #fef08a, 0 0 26px rgba(212, 160, 23, 0.45); }}
  .dex-shell.theme-autumn-ember {{ background: #fdf6ec; }}
  .diff-pill {{ font-size: 0.68rem; font-weight: 800; letter-spacing: 0.06em; padding: 2px 9px; border-radius: 999px; border: 1.5px solid currentColor; }}
  .diff-casual {{ color: #047857; background: #d1fae5; }}
  .diff-balanced {{ color: #1d4ed8; background: #dbeafe; }}
  .diff-hardcore {{ color: #b91c1c; background: #fee2e2; }}
  .look-stats {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(115px, 1fr)); gap: 10px; margin-top: 8px; }}
  .look-stat {{ background: #f8fafc; border: 2px solid var(--dex-line); border-radius: 12px; padding: 10px; text-align: center; display: flex; flex-direction: column; gap: 2px; }}
  .look-stat strong {{ font-size: 1.35rem; color: var(--dex-ink); }}
  .look-stat span {{ font-size: 0.72rem; color: var(--dex-muted); font-weight: 700; text-transform: uppercase; letter-spacing: 0.04em; }}
  .art-stage.fx-sparkle::after {{
    content: "✦"; position: absolute; top: 12px; right: 14px; font-size: 1.4rem;
    color: var(--accent); animation: pulse 2.2s ease-in-out infinite;
  }}
  @keyframes pulse {{ 0%, 100% {{ opacity: 0.45; transform: scale(0.95); }} 50% {{ opacity: 1; transform: scale(1.12); }} }}
  .art-stage img {{ max-width: 220px; max-height: 220px; width: auto; height: auto; object-fit: contain; filter: drop-shadow(0 10px 14px rgba(15, 23, 42, 0.2)); }}
  .fallback-wrap {{ flex-direction: column; align-items: center; gap: 8px; font-weight: 600; font-size: 0.9rem; color: var(--dex-muted); }}
  .cos-badges {{ display: flex; flex-wrap: wrap; gap: 6px; justify-content: center; }}
  .cos-chip {{ font-size: 0.72rem; background: #fff; color: #1e293b; border: 1.5px solid #cbd5e1; border-radius: 999px; padding: 2px 10px; font-weight: 600; }}
  .variant-switch {{ display: flex; flex-wrap: wrap; align-items: center; justify-content: center; gap: 6px; margin-top: 4px; }}
  .var-btn {{ border: 1.5px solid #262c3a; background: #fff; color: #1c2331; border-radius: 999px; padding: 4px 12px; font-size: 0.76rem; font-weight: 700; cursor: pointer; }}
  .var-btn.is-on {{ background: #262c3a; color: #fff; }}
  .var-note {{ width: 100%; text-align: center; font-size: 0.72rem; color: var(--dex-muted); }}
  .bg-starlit-route .var-note {{ color: #cbd5e1; }}
  .dex-num {{ font-weight: 800; letter-spacing: 0.08em; color: var(--dex-muted); font-size: 0.9rem; }}
  h1 {{ margin: 2px 0 6px; font-size: 2.1rem; line-height: 1.1; }}
  .agent-line {{ margin: 0 0 12px; color: var(--dex-muted); font-size: 0.98rem; }}
  .type-row {{ display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 18px; }}
  .type-pill {{ background: var(--tcol); color: #fff; padding: 3px 12px; border-radius: 999px; font-size: 0.78rem; font-weight: 800; letter-spacing: 0.05em; text-transform: uppercase; }}
  .level-box {{ background: #f8f5ef; border: 2px solid var(--dex-line); border-radius: 16px; padding: 14px 16px; }}
  .level-top {{ display: flex; justify-content: space-between; align-items: baseline; margin-bottom: 8px; gap: 12px; }}
  .lvl-big {{ font-size: 1.45rem; font-weight: 900; }}
  .xp-total {{ font-weight: 700; color: var(--dex-muted); font-size: 0.9rem; }}
  .progress-wrap {{ height: 14px; background: #e2e8f0; border-radius: 999px; overflow: hidden; border: 1.5px solid #cbd5e1; }}
  .progress-fill {{ height: 100%; background: linear-gradient(90deg, var(--accent), #f59e0b); border-radius: 999px; transition: width 0.4s ease; }}
  .level-sub {{ display: flex; justify-content: space-between; font-size: 0.8rem; color: var(--dex-muted); margin-top: 6px; }}
  .art-credit {{ margin-top: 12px; font-size: 0.76rem; color: var(--dex-muted); }}
  .art-credit a {{ color: #1d4ed8; text-decoration: none; font-weight: 600; }}
  .section {{ padding: 24px 28px; border-bottom: 1px solid var(--dex-line); }}
  .section:last-of-type {{ border-bottom: none; }}
  .sec-head {{ display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 12px; margin-bottom: 14px; }}
  h2 {{ margin: 0; font-size: 1.15rem; letter-spacing: 0.03em; text-transform: uppercase; }}
  .evo-chain {{ display: flex; align-items: center; flex-wrap: wrap; gap: 12px; justify-content: center; margin-bottom: 14px; }}
  .evo-branch-col {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(110px, 1fr)); gap: 8px; flex: 1; min-width: 240px; }}
  .evo-single-col {{ display: flex; justify-content: center; }}
  .evo-node {{ background: #f8fafc; border: 2px solid #cbd5e1; border-radius: 14px; padding: 10px 12px; text-align: center; min-width: 112px; display: flex; flex-direction: column; align-items: center; gap: 2px; }}
  .evo-node.is-current {{ border-color: var(--accent); background: #fff9f2; box-shadow: 0 0 0 3px color-mix(in srgb, var(--accent) 22%, transparent); }}
  .evo-node img {{ width: 58px; height: 58px; object-fit: contain; }}
  .evo-dex {{ font-size: 0.7rem; color: var(--dex-muted); font-weight: 700; }}
  .evo-tag {{ margin-top: 2px; font-size: 0.65rem; font-weight: 800; background: var(--accent); color: #fff; padding: 1px 7px; border-radius: 999px; }}
  .evo-arrow {{ font-size: 1.4rem; color: var(--dex-muted); font-weight: 900; }}
  .evo-callout {{ background: #f1f5f9; border-left: 4px solid #64748b; padding: 10px 14px; border-radius: 8px; font-size: 0.9rem; }}
  .evo-callout.is-ready {{ background: #fef9c3; border-color: #ca8a04; }}
  .evo-callout.is-final {{ background: #eef2ff; border-color: #4f46e5; }}
  .evo-reqs {{ margin: 8px 0 0; padding-left: 20px; font-size: 0.9rem; }}
  .special-forms {{ margin-top: 10px; display: flex; flex-wrap: wrap; align-items: center; gap: 6px; font-size: 0.82rem; }}
  .form-chip {{ background: #ede9fe; color: #5b21b6; border: 1px solid #c4b5fd; border-radius: 999px; padding: 2px 10px; font-weight: 600; }}
  .mastery-box {{ margin-top: 10px; background: #f0f9ff; border: 1px solid #bae6fd; border-radius: 10px; padding: 10px 14px; font-size: 0.86rem; }}
  .mastery-box ul {{ margin: 6px 0 0; padding-left: 18px; }}
  .milestone-card {{ background: #fafaf9; border: 2px solid var(--dex-line); border-radius: 16px; padding: 16px; margin-bottom: 12px; }}
  .m-head {{ display: flex; justify-content: space-between; align-items: flex-start; gap: 10px; }}
  .m-head h3 {{ margin: 4px 0 6px; font-size: 1.05rem; }}
  .cat-tag {{ font-size: 0.72rem; font-weight: 700; color: var(--dex-muted); text-transform: uppercase; letter-spacing: 0.05em; }}
  .m-desc {{ margin: 0 0 10px; font-size: 0.9rem; color: #334155; }}
  .m-meta {{ display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 8px; margin-top: 8px; font-size: 0.82rem; }}
  .xp-pill {{ background: #262c3a; color: #fde047; font-weight: 800; font-size: 0.75rem; padding: 3px 9px; border-radius: 999px; white-space: nowrap; }}
  .filter-bar {{ display: flex; flex-wrap: wrap; gap: 6px; }}
  .flt-btn {{ border: 1.5px solid #cbd5e1; background: #fff; color: #334155; border-radius: 999px; padding: 4px 11px; font-size: 0.75rem; font-weight: 700; cursor: pointer; }}
  .flt-btn.is-on {{ background: #262c3a; color: #fff; border-color: #262c3a; }}
  .ach-grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(260px, 1fr)); gap: 12px; }}
  .ach-card {{ border: 2px solid var(--dex-line); border-radius: 14px; padding: 14px; background: #fff; }}
  .ach-card.st-border-verified, .ach-card.st-border-completed {{ border-color: #86efac; background: #f0fdf4; }}
  .ach-card.st-border-in_progress {{ border-color: #93c5fd; background: #eff6ff; }}
  .ach-card.st-border-locked {{ background: #f8fafc; opacity: 0.85; }}
  .ach-top {{ display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px; }}
  .ach-card h4 {{ margin: 0 0 4px; font-size: 0.98rem; }}
  .cat-line, .ach-desc, .ev-line, .criteria-line {{ margin: 4px 0; font-size: 0.82rem; color: #334155; }}
  .status-badge {{ font-size: 0.68rem; font-weight: 800; letter-spacing: 0.06em; padding: 2px 8px; border-radius: 999px; border: 1.5px solid currentColor; }}
  .st-verified, .st-completed {{ color: var(--ok); background: #dcfce7; }}
  .st-in_progress {{ color: var(--prog); background: #dbeafe; }}
  .st-locked {{ color: #475569; background: #e2e8f0; }}
  .ab-grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(260px, 1fr)); gap: 12px; }}
  .ability-card {{ border: 2px solid var(--dex-line); border-radius: 14px; padding: 14px; background: #fafaf9; }}
  .ab-head {{ display: flex; justify-content: space-between; align-items: center; gap: 8px; margin-bottom: 6px; }}
  .conf-badge {{ font-size: 0.68rem; font-weight: 800; padding: 2px 8px; border-radius: 999px; }}
  .conf-emerging {{ background: #fef3c7; color: #92400e; }}
  .conf-established {{ background: #dbeafe; color: #1e40af; }}
  .conf-strong {{ background: #dcfce7; color: #166534; }}
  .gallery-grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(170px, 1fr)); gap: 10px; }}
  .badge-tile, .cos-tile {{ border: 2px solid var(--dex-line); border-radius: 12px; padding: 12px; display: flex; flex-direction: column; gap: 4px; background: #fafaf9; font-size: 0.86rem; }}
  .cos-tile.is-pending {{ border-style: dashed; border-color: #d97706; background: #fffbeb; }}
  .badge-icon {{ font-size: 1.3rem; color: #ca8a04; }}
  .timeline {{ list-style: none; margin: 0; padding: 0 0 0 18px; border-left: 3px solid var(--dex-line); }}
  .tl-item {{ position: relative; padding: 0 0 16px 16px; }}
  .tl-dot {{ position: absolute; left: -26px; top: 5px; width: 12px; height: 12px; border-radius: 50%; background: var(--accent); border: 2px solid #fff; box-shadow: 0 0 0 2px #262c3a; }}
  .tl-head {{ display: flex; flex-wrap: wrap; align-items: center; gap: 8px; margin-bottom: 4px; }}
  .tl-body p {{ margin: 2px 0; font-size: 0.88rem; }}
  .muted {{ color: var(--dex-muted); font-size: 0.8rem; }}
  .empty-state {{ color: var(--dex-muted); font-style: italic; font-size: 0.9rem; margin: 4px 0; }}
  .dex-footer {{ background: #f1ede5; padding: 14px 28px; font-size: 0.76rem; color: var(--dex-muted); border-top: 2px solid var(--dex-line); }}
  @media (max-width: 720px) {{
    .hero {{ grid-template-columns: 1fr; }}
  }}
</style>
</head>
<body>
<main class="{' '.join(chrome_classes)}">
  <header class="dex-topbar">
    <div class="dex-lights" aria-hidden="true">
      <div class="lens-big"></div>
      <div class="lens-sm lens-r"></div>
      <div class="lens-sm lens-y"></div>
      <div class="lens-sm lens-g"></div>
    </div>
    <div class="dex-title-meta">
      <div>Meta Muse · Pokémon Growth Pokédex</div>
      <div>Updated {_e(profile["meta"]["last_updated"])}</div>
    </div>
  </header>

  <section class="hero" aria-label="Agent Pokédex Summary">
    <div class="{' '.join(stage_classes)}">
      {art_html}
      <div class="cos-badges">{cos_badges_html}</div>
      {shiny_toggle_html}
    </div>
    <div>
      <div class="dex-num">NATIONAL DEX {_e(_dex_badge(avatar.get("dex_number")))} · {_e(avatar.get("form", "Standard"))}</div>
      <h1>{_e(avatar["species"])}</h1>
      <p class="agent-line">Agent: <strong>{_e(agent["name"])}</strong> — {_e(agent.get("role", "AI Agent"))}</p>
      <div class="type-row">{type_pills}</div>

      <div class="level-box">
        <div class="level-top">
          <span class="lvl-big">Lv. {int(prog["level"])} {diff_badge_html}</span>
          <span class="xp-total">{int(prog["total_xp"])} Total XP</span>
        </div>
        <div class="progress-wrap" role="progressbar" aria-label="Next level XP progress" aria-valuenow="{prog.get('next_level_progress_percent', 0)}" aria-valuemin="0" aria-valuemax="100">
          <div class="progress-fill" style="width:{prog.get('next_level_progress_percent', 0)}%"></div>
        </div>
        <div class="level-sub">
          <span>{int(prog["xp_into_level"])} / {int(prog["xp_for_next_level"])} XP to Lv. {int(prog["level"]) + 1}</span>
          <span>{prog.get('next_level_progress_percent', 0)}%</span>
        </div>
      </div>

      <p class="art-credit">
        Artwork source: <a href="{_e(avatar.get('official_page_url') or '#')}" target="_blank" rel="noopener noreferrer">{_e(avatar.get("artwork_source_name") or "Official reference")}</a>
        (accessed {_e(avatar.get("accessed_date") or "N/A")}) · Neutral standing pose · No copyrighted images bundled.
      </p>
    </div>
  </section>

  <section class="section" aria-label="Evolution Chain">
    <div class="sec-head"><h2>Evolution Chain</h2><span class="muted">{_e(evo.get("family_label", ""))}</span></div>
    <div class="evo-chain">{"".join(evo_stages_html)}</div>
    {evo_status_html}
  </section>

  <section class="section" aria-label="Active Milestones">
    <div class="sec-head"><h2>Featured Active Milestones</h2><span class="muted">Evidence-first · Difficulty: {_e(diff_mode)}</span></div>
    {active_html}
  </section>

  <section class="section" aria-label="Achievements">
    <div class="sec-head">
      <h2>Achievements ({len(all_items)})</h2>
      <div class="filter-bar" role="group" aria-label="Filter achievements by status">
        <button type="button" class="flt-btn is-on" data-filter="all">All</button>
        <button type="button" class="flt-btn" data-filter="in_progress">In Progress</button>
        <button type="button" class="flt-btn" data-filter="verified">Verified</button>
        <button type="button" class="flt-btn" data-filter="completed">Completed</button>
        <button type="button" class="flt-btn" data-filter="locked">Locked</button>
      </div>
    </div>
    <div class="ach-grid">{ach_html}</div>
  </section>

  <section class="section" aria-label="Demonstrated Abilities">
    <div class="sec-head"><h2>Demonstrated Abilities</h2><span class="muted">Recorded from real tool &amp; project evidence</span></div>
    <div class="ab-grid">{ab_html}</div>
  </section>

  <section class="section" aria-label="Visual Look and Card Studio">
    <div class="sec-head"><h2>Visual Look &amp; Card-Frame Workflow</h2><span class="muted">Standing neutral portrait · Card-inspired optional looks</span></div>
    {look_studio_html}
  </section>

  <section class="section" aria-label="Badges and Cosmetics">
    <div class="sec-head"><h2>Badges &amp; Cosmetics</h2><span class="muted">Cosmetics never modify base species identity</span></div>
    <div class="gallery-grid">{badges_html}{cos_html}</div>
  </section>

  <section class="section" aria-label="Weekly Growth Timeline">
    <div class="sec-head"><h2>Weekly Growth Timeline</h2><span class="muted">Reviewed every 7 days ({_e(profile["meta"].get("review_day", "Sunday"))})</span></div>
    {timeline_wrap}
  </section>

  <footer class="dex-footer">
    Fan-made Pokémon-inspired skill built specifically for Meta Muse. Not affiliated with or endorsed by Meta, Nintendo, Game Freak, Creatures Inc., or The Pokémon Company. Pokémon names and official artwork belong to their respective owners.
  </footer>
</main>
<script>
  document.querySelectorAll('.flt-btn').forEach(btn => {{
    btn.addEventListener('click', () => {{
      document.querySelectorAll('.flt-btn').forEach(b => b.classList.remove('is-on'));
      btn.classList.add('is-on');
      const f = btn.dataset.filter;
      document.querySelectorAll('.ach-card').forEach(card => {{
        card.style.display = (f === 'all' || card.dataset.status === f) ? '' : 'none';
      }});
    }});
  }});
  document.querySelectorAll('.var-btn').forEach(btn => {{
    btn.addEventListener('click', () => {{
      const img = document.getElementById('poke-art');
      if (!img || !btn.dataset.src) return;
      document.querySelectorAll('.var-btn').forEach(b => b.classList.remove('is-on'));
      btn.classList.add('is-on');
      img.style.display = '';
      img.src = btn.dataset.src;
      img.alt = btn.dataset.label;
    }});
  }});
</script>
</body>
</html>
"""


def write_all_views(agent_dir: Path) -> dict[str, Path]:
    """Generate and write pokedex.md, weekly-log.md, pokedex.html, and space-manifest.json for an agent."""
    profile, achievements, weekly_reviews = load_agent(agent_dir)
    paths = _agent_paths(agent_dir)
    paths["pokedex_md"].write_text(render_pokedex_md(profile, achievements, weekly_reviews), encoding="utf-8")
    paths["weekly_log_md"].write_text(render_weekly_log_md(weekly_reviews), encoding="utf-8")
    paths["pokedex_html"].write_text(render_pokedex_html(profile, achievements, weekly_reviews), encoding="utf-8")
    space_manifest_path = agent_dir / "space-manifest.json"
    save_json(space_manifest_path, build_space_manifest(profile))
    return {
        "pokedex_md": paths["pokedex_md"],
        "weekly_log_md": paths["weekly_log_md"],
        "pokedex_html": paths["pokedex_html"],
        "space_manifest": space_manifest_path,
    }
