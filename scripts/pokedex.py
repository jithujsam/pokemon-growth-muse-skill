#!/usr/bin/env python3
"""CLI for Pokémon Growth — Universal Meta Muse Skill (zero external dependencies)."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

# Allow running directly via `python3 scripts/pokedex.py`
sys.path.insert(0, str(Path(__file__).resolve().parent))

from pokedex_core import (
    PokedexError,
    add_ability,
    add_milestone,
    approve_evolution,
    build_space_manifest,
    change_species,
    check_evolution_eligibility,
    complete_milestone,
    compute_look_inventory,
    confirm_live_avatar,
    decide_cosmetic,
    export_profile,
    get_onboarding_interview,
    init_profile,
    load_agent,
    load_species_catalog,
    queue_cosmetic_suggestion,
    queue_evolution_approval,
    record_browser_verification,
    record_learning_or_trust_note,
    record_schedule_decision,
    record_space_sync,
    run_weekly_review,
    set_difficulty_mode,
    update_milestone_progress,
    validate_profile,
    verify_export_bundle,
)
from render_views import render_weekly_report_md, write_all_views


def _print_json(data: object) -> None:
    print(json.dumps(data, indent=2, ensure_ascii=False))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="pokedex",
        description="Pokémon Growth — Universal Meta Muse Skill CLI (stdlib only)",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    # list-species & interview
    sub.add_parser("list-species", help="List Pokémon included in the verified offline catalog")
    sub.add_parser("interview", help="Print the personalised Meta Muse onboarding interview prompts")

    # init
    p_init = sub.add_parser("init", help="Create a new isolated Pokédex profile for a Meta Muse agent")
    p_init.add_argument("--root", type=Path, default=Path("pokedex"), help="Root directory storing agent profiles")
    p_init.add_argument("--agent-id", required=True, help="Safe lowercase identifier (e.g., ember)")
    p_init.add_argument("--name", required=True, help="Agent display name")
    p_init.add_argument("--species", required=True, help="Official Pokémon species name or slug")
    p_init.add_argument("--role", default="General AI Agent", help="Agent role description")
    p_init.add_argument("--starting-level", type=int, default=1, help="Starting level (default: 1)")
    p_init.add_argument("--review-day", default="Sunday", help="Weekly review day (default: Sunday)")
    p_init.add_argument("--form", default=None, help="Optional official form label")
    p_init.add_argument("--difficulty", default="balanced", choices=["casual", "balanced", "hardcore"], help="Evolution & XP difficulty mode")
    p_init.add_argument("--art-style", default="official_2d", choices=["official_2d", "anime", "pixel_gameboy", "game_3d", "realistic_film"], help="Preferred avatar art style")
    p_init.add_argument("--focus", action="append", default=None, help="Personalised milestone focus area (repeatable)")
    p_init.add_argument("--pose-example", action="append", default=None, help="User-supplied neutral pose example reference (repeatable)")
    p_init.add_argument("--card-style", default=None, help="Optional preferred card-inspired frame ID")
    p_init.add_argument("--species-json", type=Path, default=None, help="Path to custom verified species JSON")
    p_init.add_argument("--render", action="store_true", help="Also generate Markdown and HTML views")

    # difficulty-set / species-change / schedule-record / look-inventory / space-manifest
    p_df = sub.add_parser("difficulty-set", help="Change difficulty mode (requires explicit user approval)")
    p_df.add_argument("--profile-dir", type=Path, required=True)
    p_df.add_argument("--mode", required=True, choices=["casual", "balanced", "hardcore"])
    p_df.add_argument("--approved-by", required=True)

    p_sc = sub.add_parser("species-change", help="Change Pokémon species while preserving ALL milestones, XP, and level")
    p_sc.add_argument("--profile-dir", type=Path, required=True)
    p_sc.add_argument("--species", required=True, help="New official Pokémon species name or slug")
    p_sc.add_argument("--approved-by", required=True)
    p_sc.add_argument("--form", default=None)
    p_sc.add_argument("--species-json", type=Path, default=None)
    p_sc.add_argument("--date", default=None)

    p_sr = sub.add_parser("schedule-record", help="Record whether user accepted or declined weekly cron scheduling")
    p_sr.add_argument("--profile-dir", type=Path, required=True)
    p_sr.add_argument("--decision", required=True, choices=["accepted", "declined"])
    p_sr.add_argument("--timezone", default=None)
    p_sr.add_argument("--cron", default=None)
    p_sr.add_argument("--date", default=None)

    p_lk = sub.add_parser("look-inventory", help="Show available forms, neutral portraits, card frames, and looks")
    p_lk.add_argument("--profile-dir", type=Path, required=True)

    p_sp = sub.add_parser("space-manifest", help="Emit the Meta Muse Space Pokédex web app manifest")
    p_sp.add_argument("--profile-dir", type=Path, required=True)

    p_sl = sub.add_parser("space-link", help="Save real Meta Muse Space slug/ID after artifact.create_web_* / artifact.edit succeeds")
    p_sl.add_argument("--profile-dir", type=Path, required=True)
    p_sl.add_argument("--space-id", required=True, help="Space slug or ID returned by artifact.create_web_*")
    p_sl.add_argument("--title", default=None)
    p_sl.add_argument("--date", default=None)

    p_av = sub.add_parser("avatar-confirm", help="Mark live Muse avatar as set ONLY after avatar.set succeeds")
    p_av.add_argument("--profile-dir", type=Path, required=True)
    p_av.add_argument("--source", default="avatar.set")
    p_av.add_argument("--style", default=None, choices=["official_2d", "anime", "pixel_gameboy", "game_3d", "realistic_film"])
    p_av.add_argument("--ref-url", action="append", default=None, help="Official reference URL consulted (repeatable)")
    p_av.add_argument("--date", default=None)

    p_bv = sub.add_parser("browser-verify", help="Mark browser/pose verification true ONLY after an actual browser check")
    p_bv.add_argument("--profile-dir", type=Path, required=True)
    p_bv.add_argument("--url", required=True, help="Verified https:// URL")
    p_bv.add_argument("--no-pose", action="store_true", help="Do not mark pose_verified true")
    p_bv.add_argument("--date", default=None)

    # milestone add
    p_ms = sub.add_parser("milestone-add", help="Add an active milestone or completed achievement")
    p_ms.add_argument("--profile-dir", type=Path, required=True)
    p_ms.add_argument("--id", required=True)
    p_ms.add_argument("--name", required=True)
    p_ms.add_argument("--category", required=True)
    p_ms.add_argument("--description", required=True)
    p_ms.add_argument("--criteria", required=True)
    p_ms.add_argument("--xp", required=True, help="Tier (small/significant/major/exceptional) or positive integer")
    p_ms.add_argument("--status", default="in_progress", choices=["locked", "in_progress", "completed", "verified"])
    p_ms.add_argument("--evidence", default=None)
    p_ms.add_argument("--progress", type=float, default=None)
    p_ms.add_argument("--progress-basis", default=None)
    p_ms.add_argument("--date-started", default=None)
    p_ms.add_argument("--date-completed", default=None)
    p_ms.add_argument("--dedup-key", default=None)

    # milestone progress
    p_mp = sub.add_parser("milestone-progress", help="Update partial progress without awarding XP")
    p_mp.add_argument("--profile-dir", type=Path, required=True)
    p_mp.add_argument("--id", required=True)
    p_mp.add_argument("--progress", type=float, required=True)
    p_mp.add_argument("--progress-basis", required=True)
    p_mp.add_argument("--evidence", default=None)
    p_mp.add_argument("--date", default=None)

    # milestone complete
    p_mc = sub.add_parser("milestone-complete", help="Complete/verify a milestone with evidence and award XP")
    p_mc.add_argument("--profile-dir", type=Path, required=True)
    p_mc.add_argument("--id", required=True)
    p_mc.add_argument("--evidence", required=True)
    p_mc.add_argument("--date", default=None)
    p_mc.add_argument("--unverified", action="store_true", help="Mark as completed instead of verified")

    # ability add
    p_ab = sub.add_parser("ability-add", help="Record or strengthen a demonstrated ability")
    p_ab.add_argument("--profile-dir", type=Path, required=True)
    p_ab.add_argument("--name", required=True)
    p_ab.add_argument("--meaning", required=True)
    p_ab.add_argument("--evidence", required=True)
    p_ab.add_argument("--confidence", default="emerging", choices=["emerging", "established", "strong"])
    p_ab.add_argument("--date", default=None)

    # learning / trust note
    p_nt = sub.add_parser("note-add", help="Record a learning opportunity or trust issue (0 XP deducted)")
    p_nt.add_argument("--profile-dir", type=Path, required=True)
    p_nt.add_argument("--type", required=True, choices=["learning_opportunity", "trust_issue"])
    p_nt.add_argument("--summary", required=True)
    p_nt.add_argument("--action", required=True)
    p_nt.add_argument("--date", default=None)

    # evolution check / request / approve
    p_ec = sub.add_parser("evolution-check", help="Check canonical evolution eligibility")
    p_ec.add_argument("--profile-dir", type=Path, required=True)

    p_er = sub.add_parser("evolution-request", help="Queue an evolution approval request")
    p_er.add_argument("--profile-dir", type=Path, required=True)

    p_ea = sub.add_parser("evolution-approve", help="Approve and execute a queued canonical evolution")
    p_ea.add_argument("--profile-dir", type=Path, required=True)
    p_ea.add_argument("--target", required=True, help="Canonical evolved species slug")
    p_ea.add_argument("--approved-by", required=True)
    p_ea.add_argument("--note", default="")
    p_ea.add_argument("--date", default=None)

    # cosmetic suggest / decide
    p_cs = sub.add_parser("cosmetic-suggest", help="Queue an optional cosmetic suggestion (never auto-applies)")
    p_cs.add_argument("--profile-dir", type=Path, required=True)
    p_cs.add_argument("--prefer", default=None, help="Optional cosmetic ID (e.g., cos-official-shiny)")
    p_cs.add_argument("--reason", default=None)
    p_cs.add_argument("--date", default=None)

    p_cd = sub.add_parser("cosmetic-decide", help="Approve or decline a pending cosmetic suggestion")
    p_cd.add_argument("--profile-dir", type=Path, required=True)
    p_cd.add_argument("--id", required=True)
    p_cd.add_argument("--decision", required=True, choices=["approved", "declined"])
    p_cd.add_argument("--by", required=True)
    p_cd.add_argument("--date", default=None)

    # weekly review
    p_rv = sub.add_parser("review", help="Run a truthful 7-day weekly Pokédex review")
    p_rv.add_argument("--profile-dir", type=Path, required=True)
    p_rv.add_argument("--date", default=None, help="Review end date (YYYY-MM-DD)")
    p_rv.add_argument("--prefer-cosmetic", default=None)
    p_rv.add_argument("--no-persist", action="store_true")
    p_rv.add_argument("--markdown", action="store_true", help="Print Markdown weekly report instead of JSON")

    # render / validate / export / verify-export
    p_rd = sub.add_parser("render", help="Render pokedex.md, weekly-log.md, and pokedex.html")
    p_rd.add_argument("--profile-dir", type=Path, required=True)

    p_vl = sub.add_parser("validate", help="Validate profile integrity, XP math, evidence, and canon rules")
    p_vl.add_argument("--profile-dir", type=Path, required=True)

    p_ex = sub.add_parser("export", help="Export a portable JSON bundle with SHA-256 manifest")
    p_ex.add_argument("--profile-dir", type=Path, required=True)
    p_ex.add_argument("--out", type=Path, required=True)

    p_vx = sub.add_parser("verify-export", help="Verify checksum integrity of an exported bundle")
    p_vx.add_argument("--bundle", type=Path, required=True)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        cmd = args.command
        if cmd == "list-species":
            cat = load_species_catalog()
            rows = [
                {
                    "slug": k,
                    "dex_number": v["dex_number"],
                    "name": v["name"],
                    "types": v["types"],
                    "can_evolve": v["can_evolve"],
                }
                for k, v in cat["species"].items()
            ]
            _print_json(rows)
        elif cmd == "interview":
            _print_json(get_onboarding_interview())
        elif cmd == "init":
            custom = json.loads(args.species_json.read_text(encoding="utf-8")) if args.species_json else None
            out_dir = init_profile(
                args.root,
                args.agent_id,
                args.name,
                args.species,
                role=args.role,
                starting_level=args.starting_level,
                review_day=args.review_day,
                form=args.form,
                difficulty_mode=args.difficulty,
                art_style=args.art_style,
                focus_areas=args.focus,
                pose_examples=args.pose_example,
                preferred_card_style=args.card_style,
                custom_species=custom,
            )
            if args.render:
                write_all_views(out_dir)
            _print_json({"created": str(out_dir)})
        elif cmd == "difficulty-set":
            _print_json(set_difficulty_mode(args.profile_dir, args.mode, approved_by=args.approved_by))
        elif cmd == "species-change":
            custom = json.loads(args.species_json.read_text(encoding="utf-8")) if args.species_json else None
            _print_json(
                change_species(
                    args.profile_dir,
                    args.species,
                    approved_by=args.approved_by,
                    form=args.form,
                    custom_species=custom,
                    updated_date=args.date,
                )
            )
        elif cmd == "schedule-record":
            _print_json(
                record_schedule_decision(
                    args.profile_dir,
                    decision=args.decision,
                    timezone_name=args.timezone,
                    cron_expression=args.cron,
                    updated_date=args.date,
                )
            )
        elif cmd == "look-inventory":
            profile, _, _ = load_agent(args.profile_dir)
            _print_json(compute_look_inventory(profile))
        elif cmd == "space-manifest":
            profile, _, _ = load_agent(args.profile_dir)
            _print_json(build_space_manifest(profile))
        elif cmd == "space-link":
            _print_json(
                record_space_sync(
                    args.profile_dir,
                    space_id=args.space_id,
                    title=args.title,
                    synced_date=args.date,
                )
            )
        elif cmd == "avatar-confirm":
            _print_json(
                confirm_live_avatar(
                    args.profile_dir,
                    source=args.source,
                    art_style=args.style,
                    reference_urls=args.ref_url,
                    updated_date=args.date,
                )
            )
        elif cmd == "browser-verify":
            _print_json(
                record_browser_verification(
                    args.profile_dir,
                    verified_url=args.url,
                    pose_verified=not args.no_pose,
                    verified_date=args.date,
                )
            )
        elif cmd == "milestone-add":
            xp_val: int | str = int(args.xp) if args.xp.isdigit() else args.xp
            rec = add_milestone(
                args.profile_dir,
                milestone_id=args.id,
                name=args.name,
                category=args.category,
                description=args.description,
                completion_criteria=args.criteria,
                xp_reward=xp_val,
                status=args.status,
                evidence=args.evidence,
                progress_percent=args.progress,
                progress_basis=args.progress_basis,
                date_started=args.date_started,
                date_completed=args.date_completed,
                dedup_key=args.dedup_key,
            )
            _print_json(rec)
        elif cmd == "milestone-progress":
            rec = update_milestone_progress(
                args.profile_dir,
                args.id,
                progress_percent=args.progress,
                progress_basis=args.progress_basis,
                evidence=args.evidence,
                updated_date=args.date,
            )
            _print_json(rec)
        elif cmd == "milestone-complete":
            res = complete_milestone(
                args.profile_dir,
                args.id,
                evidence=args.evidence,
                verified=not args.unverified,
                date_completed=args.date,
            )
            _print_json(res)
        elif cmd == "ability-add":
            _print_json(
                add_ability(
                    args.profile_dir,
                    name=args.name,
                    meaning=args.meaning,
                    evidence=args.evidence,
                    confidence=args.confidence,
                    date_unlocked=args.date,
                )
            )
        elif cmd == "note-add":
            _print_json(
                record_learning_or_trust_note(
                    args.profile_dir,
                    note_type=args.type,
                    summary=args.summary,
                    corrective_action=args.action,
                    date_recorded=args.date,
                )
            )
        elif cmd == "evolution-check":
            profile, achievements, _ = load_agent(args.profile_dir)
            _print_json(check_evolution_eligibility(profile, achievements))
        elif cmd == "evolution-request":
            _print_json(queue_evolution_approval(args.profile_dir))
        elif cmd == "evolution-approve":
            _print_json(
                approve_evolution(
                    args.profile_dir,
                    target_slug=args.target,
                    approved_by=args.approved_by,
                    note=args.note,
                    approved_date=args.date,
                )
            )
        elif cmd == "cosmetic-suggest":
            _print_json(
                queue_cosmetic_suggestion(
                    args.profile_dir,
                    prefer_id=args.prefer,
                    suggested_date=args.date,
                    reason=args.reason,
                )
            )
        elif cmd == "cosmetic-decide":
            _print_json(
                decide_cosmetic(
                    args.profile_dir,
                    args.id,
                    decision=args.decision,
                    decided_by=args.by,
                    decided_date=args.date,
                )
            )
        elif cmd == "review":
            rev = run_weekly_review(
                args.profile_dir,
                review_date=args.date,
                prefer_cosmetic_id=args.prefer_cosmetic,
                persist=not args.no_persist,
            )
            if args.markdown:
                print(render_weekly_report_md(rev))
            else:
                _print_json(rev)
        elif cmd == "render":
            out = write_all_views(args.profile_dir)
            _print_json({k: str(v) for k, v in out.items()})
        elif cmd == "validate":
            errs = validate_profile(args.profile_dir)
            if errs:
                _print_json({"valid": False, "errors": errs})
                return 1
            _print_json({"valid": True, "errors": []})
        elif cmd == "export":
            bundle = export_profile(args.profile_dir, args.out)
            _print_json({"exported": str(args.out), "sha256": bundle["manifest"]["sha256"]})
        elif cmd == "verify-export":
            ok = verify_export_bundle(args.bundle)
            _print_json({"valid": ok})
            return 0 if ok else 1
        return 0
    except PokedexError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
