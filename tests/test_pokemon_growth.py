"""Comprehensive test suite for Pokémon Growth — Universal Meta Muse Skill.

Covers all 10 required scenarios plus anti-farming, branching evolution,
unverified custom species, XSS escaping, and example profile integrity.
"""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))

from pokedex_core import (
    PokedexError,
    add_ability,
    add_milestone,
    approve_evolution,
    build_space_manifest,
    check_evolution_eligibility,
    complete_milestone,
    compute_level_from_xp,
    compute_look_inventory,
    confirm_live_avatar,
    decide_cosmetic,
    export_profile,
    get_onboarding_interview,
    init_profile,
    load_agent,
    queue_cosmetic_suggestion,
    queue_evolution_approval,
    record_browser_verification,
    record_learning_or_trust_note,
    record_space_sync,
    run_weekly_review,
    set_difficulty_mode,
    total_xp_for_level,
    update_milestone_progress,
    validate_profile,
    verify_export_bundle,
)
from render_views import render_pokedex_html, render_pokedex_md, render_weekly_report_md, write_all_views


class TestPokemonGrowthScenarios(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_01_new_agent_chooses_charmander(self) -> None:
        d = init_profile(
            self.root,
            "ember-test",
            "Ember",
            "Charmander",
            role="Research Assistant",
            starting_level=1,
            created_date="2027-01-01",
        )
        profile, achievements, reviews = load_agent(d)
        self.assertEqual(profile["avatar"]["species"], "Charmander")
        self.assertEqual(profile["avatar"]["dex_number"], 4)
        self.assertEqual(profile["progression"]["level"], 1)
        self.assertEqual(profile["progression"]["total_xp"], 0)
        self.assertTrue(profile["evolution"]["can_evolve"])
        self.assertTrue(profile["evolution"]["chain_verified"])
        self.assertEqual(profile["evolution"]["chain_stages"], [["charmander"], ["charmeleon"], ["charizard"]])
        self.assertFalse(profile["avatar"]["bundled_copyrighted_assets"])
        self.assertEqual(validate_profile(d), [])

    def test_02_new_agent_chooses_already_evolved_pokemon(self) -> None:
        d = init_profile(
            self.root,
            "blaze-test",
            "Blaze",
            "Charizard",
            role="Architecture Specialist",
            starting_level=36,
            created_date="2027-01-01",
        )
        profile, achievements, _ = load_agent(d)
        self.assertEqual(profile["avatar"]["species"], "Charizard")
        self.assertEqual(profile["evolution"]["current_stage"], 3)
        self.assertFalse(profile["evolution"]["can_evolve"])
        # No forced reset to Charmander, no fake achievements fabricated for baseline level!
        self.assertEqual(len(achievements["items"]), 0)
        self.assertEqual(profile["progression"]["level"], 36)
        self.assertEqual(profile["progression"]["earned_xp"], 0)
        self.assertEqual(profile["progression"]["starting_baseline_xp"], total_xp_for_level(36))
        # Mega/Gigantamax kept strictly as special_forms, never next_evolutions
        self.assertEqual(profile["evolution"]["next_evolutions"], [])
        self.assertGreaterEqual(len(profile["evolution"]["special_forms"]), 2)
        self.assertEqual(validate_profile(d), [])

    def test_03_agent_chooses_pokemon_without_evolution(self) -> None:
        d = init_profile(
            self.root,
            "tide-test",
            "Tide",
            "Lapras",
            role="Documentation Navigator",
            created_date="2027-01-01",
        )
        profile, achievements, _ = load_agent(d)
        self.assertEqual(profile["avatar"]["species"], "Lapras")
        self.assertFalse(profile["evolution"]["can_evolve"])
        self.assertEqual(profile["evolution"]["next_evolutions"], [])
        self.assertGreaterEqual(len(profile["evolution"]["mastery_milestones"]), 2)
        evo_check = check_evolution_eligibility(profile, achievements)
        self.assertFalse(evo_check["eligible"])
        self.assertIn("mastery milestones", evo_check["reason"])
        self.assertEqual(validate_profile(d), [])

    def test_04_agent_completes_major_milestone(self) -> None:
        d = init_profile(self.root, "nova", "Nova", "Charmander", created_date="2027-01-01")
        add_milestone(
            d,
            milestone_id="ms-01",
            name="Ship Zero-Dep Validator",
            category="Execution and delivery",
            description="Built and tested a schema validator script.",
            completion_criteria="All test cases pass with zero external packages.",
            xp_reward="exceptional",
            status="in_progress",
            criteria_checklist=[
                {"label": "Write validator", "done": False},
                {"label": "Pass unit tests", "done": False},
            ],
            date_started="2027-01-02",
            unlocks={
                "badge": {"name": "Clean Builder Badge", "description": "Delivered verified tooling."},
                "ability": {
                    "name": "Schema Verification",
                    "meaning": "Designs and verifies structured records with zero regressions.",
                    "confidence": "emerging",
                },
            },
        )
        result = complete_milestone(
            d,
            "ms-01",
            evidence="scripts/validator.py committed; 12/12 unittest cases passing.",
            date_completed="2027-01-05",
        )
        self.assertEqual(result["xp_awarded"], 100)
        self.assertEqual(result["previous_level"], 1)
        self.assertEqual(result["new_level"], 2)
        profile, _, _ = load_agent(d)
        self.assertEqual(profile["progression"]["total_xp"], 100)
        self.assertEqual(len(profile["badges"]), 1)
        self.assertEqual(len(profile["abilities"]), 1)
        self.assertEqual(profile["abilities"][0]["confidence"], "emerging")
        self.assertEqual(validate_profile(d), [])

    def test_05_agent_makes_partial_milestone_progress(self) -> None:
        d = init_profile(self.root, "quill", "Quill", "Pikachu", created_date="2027-01-01")
        add_milestone(
            d,
            milestone_id="ms-partial",
            name="Audit 10 Primary Sources",
            category="Research and discovery",
            description="Cross-verify 10 technical docs.",
            completion_criteria="All 10 docs checked and cited.",
            xp_reward="major",
            status="in_progress",
            progress_percent=20,
            progress_basis="2 of 10 sources audited.",
            date_started="2027-01-02",
        )
        updated = update_milestone_progress(
            d,
            "ms-partial",
            progress_percent=60,
            progress_basis="6 of 10 sources audited.",
            evidence="Notes logged for sources 1–6.",
            updated_date="2027-01-06",
        )
        self.assertEqual(updated["progress_percent"], 60.0)
        profile, _, _ = load_agent(d)
        # No premature XP awarded!
        self.assertEqual(profile["progression"]["total_xp"], 0)
        self.assertEqual(profile["progression"]["level"], 1)
        self.assertEqual(validate_profile(d), [])

    def test_06_agent_has_no_meaningful_weekly_accomplishments(self) -> None:
        d = init_profile(self.root, "quiet", "Quiet", "Charmander", created_date="2027-01-01")
        review = run_weekly_review(d, review_date="2027-01-08")
        self.assertFalse(review["meaningful_growth"])
        self.assertEqual(review["xp_earned"], 0)
        self.assertEqual(review["level_before"], 1)
        self.assertEqual(review["level_after"], 1)
        self.assertIn("No milestone completed this week. Current progress is unchanged.", review["summary_message"])
        md = render_weekly_report_md(review)
        self.assertIn("No milestone completed this week. Current progress is unchanged.", md)
        self.assertEqual(validate_profile(d), [])

    def test_07_agent_qualifies_for_evolution_requires_approval(self) -> None:
        # Linear evolution: Charmander -> Charmeleon at Lv 16
        d = init_profile(self.root, "cinder", "Cinder", "Charmander", starting_level=15, created_date="2027-01-01")
        add_milestone(
            d,
            milestone_id="ms-evo",
            name="Lead Multi-Phase System Launch",
            category="Project completion",
            description="Completed full launch lifecycle.",
            completion_criteria="Deployed and validated end-to-end.",
            xp_reward=150,  # Lv 15 -> 16 needs 150 XP
            status="completed",
            evidence="Release checklist completed and verified.",
            date_completed="2027-01-04",
        )
        profile, achievements, _ = load_agent(d)
        self.assertEqual(profile["progression"]["level"], 16)
        # MUST NOT auto-evolve!
        self.assertEqual(profile["avatar"]["species"], "Charmander")
        evo_status = check_evolution_eligibility(profile, achievements)
        self.assertTrue(evo_status["eligible"])
        self.assertEqual(evo_status["options"][0]["to"], "charmeleon")

        req = queue_evolution_approval(d, suggested_date="2027-01-05")
        self.assertEqual(req["status"], "pending")
        # Still Charmander until approved!
        profile, _, _ = load_agent(d)
        self.assertEqual(profile["avatar"]["species"], "Charmander")

        # Reject empty approver
        with self.assertRaises(PokedexError):
            approve_evolution(d, target_slug="charmeleon", approved_by="   ")

        # Approve evolution
        approve_evolution(d, target_slug="charmeleon", approved_by="Trainer Alex", approved_date="2027-01-06")
        profile, _, _ = load_agent(d)
        self.assertEqual(profile["avatar"]["species"], "Charmeleon")
        self.assertEqual(profile["evolution"]["current_stage"], 2)
        self.assertEqual(len(profile["evolution"]["history"]), 2)
        self.assertIsNone(profile["evolution"]["pending_evolution_approval"])
        self.assertEqual(validate_profile(d), [])

    def test_07b_branching_evolution_eevee(self) -> None:
        d = init_profile(self.root, "vee", "Vee", "Eevee", starting_level=10, created_date="2027-01-01")
        for i in range(4):
            add_milestone(
                d,
                milestone_id=f"ms-v{i}",
                name=f"Verified Milestone {i}",
                category="Problem solving",
                description="Real verified milestone.",
                completion_criteria="Checked.",
                xp_reward="small",
                status="verified",
                evidence=f"ref://evidence-{i}",
                date_completed=f"2027-01-0{i + 2}",
            )
        profile, achievements, _ = load_agent(d)
        check = check_evolution_eligibility(profile, achievements)
        self.assertTrue(check["eligible"])
        self.assertTrue(check["is_branching"])
        self.assertEqual(len(check["options"]), 8)

        # User picks Umbreon branch explicitly
        approve_evolution(d, target_slug="umbreon", approved_by="Trainer Sam", approved_date="2027-01-07")
        profile, _, _ = load_agent(d)
        self.assertEqual(profile["avatar"]["species"], "Umbreon")
        self.assertFalse(profile["evolution"]["can_evolve"])
        self.assertEqual(validate_profile(d), [])

    def test_08_shiny_makeover_suggestion_requires_approval(self) -> None:
        d = init_profile(self.root, "volt", "Volt", "Pikachu", created_date="2027-01-01")
        add_milestone(
            d,
            milestone_id="ms-s1",
            name="Automate Daily Triage",
            category="Execution and delivery",
            description="Built reliable triage helper.",
            completion_criteria="Verified over 5 runs.",
            xp_reward="major",
            status="verified",
            evidence="5 passing triage logs.",
            date_completed="2027-01-03",
        )
        suggestion = queue_cosmetic_suggestion(d, prefer_id="cos-official-shiny", suggested_date="2027-01-04")
        self.assertIsNotNone(suggestion)
        self.assertTrue(suggestion["shiny_details"]["is_official_shiny"])
        self.assertIn("other/home/shiny/25.png", suggestion["shiny_details"]["official_reference_url"])
        # Must NOT auto-apply or count as XP growth
        profile, _, _ = load_agent(d)
        self.assertEqual(profile["cosmetics"]["active"]["variant"], "standard")
        self.assertEqual(profile["progression"]["total_xp"], 50)

        # Approve shiny cosmetic
        decide_cosmetic(d, "cos-official-shiny", decision="approved", decided_by="Trainer Lee", decided_date="2027-01-05")
        profile, _, _ = load_agent(d)
        self.assertEqual(profile["cosmetics"]["active"]["variant"], "shiny")
        # Standard official artwork stays preserved as default reference!
        self.assertIn("pokemon.com/static-assets/content-assets/cms2/img/pokedex/full/025.png", profile["avatar"]["official_artwork_url"])
        # Still no XP gained from cosmetic!
        self.assertEqual(profile["progression"]["total_xp"], 50)
        self.assertEqual(validate_profile(d), [])

    def test_09_two_agents_maintain_independent_records(self) -> None:
        d_a = init_profile(self.root, "agent-alpha", "Alpha", "Charmander", created_date="2027-01-01")
        d_b = init_profile(self.root, "agent-beta", "Beta", "Pikachu", created_date="2027-01-01")
        add_milestone(
            d_a,
            milestone_id="ms-a1",
            name="Alpha Only Achievement",
            category="Research and discovery",
            description="Only belongs to Alpha.",
            completion_criteria="Done.",
            xp_reward="major",
            status="verified",
            evidence="alpha-doc.md",
        )
        add_ability(
            d_b,
            name="Swift Synthesis",
            meaning="Summarises technical threads cleanly.",
            evidence="beta-summary.md",
            confidence="established",
        )
        prof_a, ach_a, _ = load_agent(d_a)
        prof_b, ach_b, _ = load_agent(d_b)
        self.assertEqual(prof_a["progression"]["total_xp"], 50)
        self.assertEqual(prof_b["progression"]["total_xp"], 0)
        self.assertEqual(len(ach_a["items"]), 1)
        self.assertEqual(len(ach_b["items"]), 0)
        self.assertEqual(len(prof_a["abilities"]), 0)
        self.assertEqual(len(prof_b["abilities"]), 1)
        self.assertEqual(validate_profile(d_a), [])
        self.assertEqual(validate_profile(d_b), [])

    def test_10_agent_exports_portable_pokedex(self) -> None:
        d = init_profile(self.root, "exp-agent", "Atlas", "Charmander", created_date="2027-01-01")
        add_milestone(
            d,
            milestone_id="ms-e1",
            name="Complete Onboarding Guide",
            category="Collaboration and coordination",
            description="Clear onboarding doc.",
            completion_criteria="Reviewed and published.",
            xp_reward="significant",
            status="verified",
            evidence="docs/onboarding.md",
            date_completed="2027-01-03",
        )
        run_weekly_review(d, review_date="2027-01-07")
        out_bundle = self.root / "atlas-export.json"
        bundle = export_profile(d, out_bundle)
        self.assertEqual(bundle["export_format"], "pokemon-growth-portable-bundle")
        self.assertFalse(bundle["manifest"]["includes_private_logs"])
        self.assertFalse(bundle["manifest"]["includes_copyrighted_assets"])
        self.assertTrue(verify_export_bundle(out_bundle))

        # Tampering fails checksum verification
        tampered = json.loads(out_bundle.read_text(encoding="utf-8"))
        tampered["data"]["profile"]["progression"]["total_xp"] = 99999
        tampered_path = self.root / "tampered.json"
        tampered_path.write_text(json.dumps(tampered), encoding="utf-8")
        self.assertFalse(verify_export_bundle(tampered_path))

    def test_anti_farming_and_trust_rules(self) -> None:
        d = init_profile(self.root, "guard", "Guard", "Charmander", created_date="2027-01-01")
        # Reject completion without evidence
        with self.assertRaises(PokedexError):
            add_milestone(
                d,
                milestone_id="ms-bad-1",
                name="Fake Win",
                category="Execution and delivery",
                description="No evidence.",
                completion_criteria="Done.",
                xp_reward="major",
                status="verified",
                evidence="",
            )
        # Reject arbitrary percentage without basis/checklist
        with self.assertRaises(PokedexError):
            add_milestone(
                d,
                milestone_id="ms-bad-2",
                name="Arbitrary Progress",
                category="Execution and delivery",
                description="Made up percent.",
                completion_criteria="Done.",
                xp_reward="small",
                status="in_progress",
                progress_percent=73,
            )
        # Reject duplicate accomplishment fingerprint
        add_milestone(
            d,
            milestone_id="ms-real",
            name="Write Test Suite",
            category="Reliability and quality",
            description="Built unit tests.",
            completion_criteria="All green.",
            xp_reward="major",
            status="verified",
            evidence="tests/test_app.py passing",
        )
        with self.assertRaises(PokedexError):
            add_milestone(
                d,
                milestone_id="ms-dup",
                name="Write Test Suite",
                category="Reliability and quality",
                description="Split duplicate.",
                completion_criteria="All green.",
                xp_reward="major",
                status="verified",
                evidence="tests/test_app.py passing",
            )
        # Learning/trust notes never deduct XP
        record_learning_or_trust_note(
            d,
            note_type="learning_opportunity",
            summary="Missed edge case on date parsing.",
            corrective_action="Added regression test.",
            date_recorded="2027-01-05",
        )
        profile, _, _ = load_agent(d)
        self.assertEqual(profile["progression"]["total_xp"], 50)
        self.assertEqual(profile["learning_and_trust_log"][0]["xp_deducted"], 0)
        self.assertEqual(validate_profile(d), [])

    def test_uncatalogued_species_stays_honest(self) -> None:
        d = init_profile(self.root, "mystery", "Mystery", "Missingno-Test", created_date="2027-01-01")
        profile, _, _ = load_agent(d)
        self.assertFalse(profile["evolution"]["chain_verified"])
        self.assertIsNone(profile["evolution"]["can_evolve"])
        self.assertIsNone(profile["avatar"]["dex_number"])
        self.assertEqual(validate_profile(d), [])

    def test_html_renderer_escapes_and_renders_accessible_views(self) -> None:
        d = init_profile(self.root, "xss", "<script>alert(1)</script>", "Charmander", created_date="2027-01-01")
        views = write_all_views(d)
        html_text = views["pokedex_html"].read_text(encoding="utf-8")
        self.assertNotIn("<script>alert(1)</script>", html_text)
        self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt;", html_text)
        self.assertIn("Meta Muse", html_text)
        self.assertIn("Evolution Chain", html_text)
        self.assertIn("Official artwork", html_text)
        md_text = views["pokedex_md"].read_text(encoding="utf-8")
        self.assertIn("Meta Muse", md_text)

    def test_bundled_examples_are_valid_and_generic(self) -> None:
        examples_dir = REPO_ROOT / "examples"
        if not examples_dir.exists():
            self.skipTest("examples/ not generated yet")
        for sub in sorted(examples_dir.iterdir()):
            if sub.is_dir():
                errs = validate_profile(sub)
                self.assertEqual(errs, [], f"Example {sub.name} failed validation: {errs}")
                # Ensure zero hardcoded Mochi/Pika references in public examples
                for file in sub.glob("*"):
                    if file.is_file():
                        txt = file.read_text(encoding="utf-8").lower()
                        self.assertNotIn("mochi", txt, f"Found 'mochi' in {file}")
                        self.assertNotIn("pika_backend", txt, f"Found 'pika_backend' in {file}")


    def test_11_onboarding_interview_and_muse_space_manifest(self) -> None:
        prompts = get_onboarding_interview()
        self.assertGreaterEqual(len(prompts), 5)
        self.assertIn("Which Pokémon do you like", prompts[0]["question"])
        d = init_profile(
            self.root,
            "space-agent",
            "Aurora",
            "Charmander",
            difficulty_mode="balanced",
            focus_areas=["Research", "Docs"],
            pose_examples=["Standing calmly facing camera"],
            preferred_card_style="cos-card-classic-matte",
            created_date="2027-01-01",
        )
        views = write_all_views(d)
        self.assertTrue(views["space_manifest"].exists())
        manifest = json.loads(views["space_manifest"].read_text(encoding="utf-8"))
        self.assertEqual(manifest["platform"], "Meta Muse")
        self.assertTrue(manifest["auto_create_on_install"])
        self.assertEqual(manifest["pose_policy"], "standing_neutral_camera_facing")
        self.assertEqual(manifest["entry_file"], "pokedex.html")
        self.assertEqual(validate_profile(d), [])

    def test_12_difficulty_modes_control_xp_and_evolution(self) -> None:
        d = init_profile(
            self.root,
            "hc-agent",
            "Granite",
            "Charmander",
            starting_level=19,
            difficulty_mode="hardcore",
            created_date="2027-01-01",
        )
        # Hardcore mode rejects small/significant XP milestones
        with self.assertRaises(PokedexError):
            add_milestone(
                d,
                milestone_id="ms-small",
                name="Tiny Task",
                category="Execution and delivery",
                description="Too small for hardcore mode.",
                completion_criteria="Done.",
                xp_reward="small",
                status="verified",
                evidence="small.md",
            )
        # Major milestone succeeds in hardcore mode
        add_milestone(
            d,
            milestone_id="ms-major",
            name="Ship Core Architecture",
            category="Project completion",
            description="Big verified milestone.",
            completion_criteria="Verified end-to-end.",
            xp_reward="major",
            status="verified",
            evidence="arch-release.md",
        )
        prof, ach, _ = load_agent(d)
        evo = check_evolution_eligibility(prof, ach)
        # Hardcore scales Charmander min_level 16 * 1.25 = 20 and min_ach = 5
        self.assertFalse(evo["eligible"])
        self.assertEqual(evo["difficulty_mode"], "hardcore")
        # Require explicit approver to switch difficulty
        with self.assertRaises(PokedexError):
            set_difficulty_mode(d, "casual", approved_by="  ")
        set_difficulty_mode(d, "casual", approved_by="Trainer Alex")
        prof, ach, _ = load_agent(d)
        evo_casual = check_evolution_eligibility(prof, ach)
        self.assertTrue(evo_casual["eligible"])
        self.assertEqual(validate_profile(d), [])

    def test_13_neutral_pose_validation_and_single_stage_look_inventory(self) -> None:
        d = init_profile(self.root, "lapras-look", "Harbor", "Lapras", created_date="2027-01-01")
        prof, _, _ = load_agent(d)
        inv = compute_look_inventory(prof)
        self.assertTrue(inv["is_non_evolving"])
        self.assertEqual(inv["pose_requirement"], "standing_neutral_camera_facing")
        self.assertGreaterEqual(inv["counts"]["official_portrait_styles"], 3)
        self.assertGreaterEqual(inv["counts"]["card_inspired_frames"], 4)
        self.assertGreaterEqual(inv["counts"]["environment_backdrops"], 4)
        self.assertIsNotNone(inv["single_stage_note"])
        views = write_all_views(d)
        html_text = views["pokedex_html"].read_text(encoding="utf-8")
        self.assertIn("Visual Look &amp; Card-Frame Workflow", html_text)
        self.assertIn("HOME 3D", html_text)
        # Validator must reject action/mid-move pose styles
        prof["avatar"]["pose_spec"]["style"] = "mid_attack_action"
        (d / "profile.json").write_text(json.dumps(prof, indent=2), encoding="utf-8")
        errs = validate_profile(d)
        self.assertTrue(any("standing_neutral_camera_facing" in e for e in errs))


    def test_14_skill_yaml_and_fetch_species_helpers(self) -> None:
        skill_yaml = REPO_ROOT / "skill.yaml"
        self.assertTrue(skill_yaml.exists())
        text = skill_yaml.read_text(encoding="utf-8")
        self.assertIn("name: pokemon_growth", text)
        self.assertIn("title: Pokémon Growth", text)
        self.assertIn("category: productivity", text)
        self.assertIn("include_in_prompt: true", text)

        import fetch_species
        trig, cond, lvl = fetch_species._format_condition({"trigger": {"name": "level-up"}, "min_level": 16})
        self.assertEqual((trig, cond, lvl), ("level", "Level 16", 16))
        self.assertEqual(fetch_species._species_id_from_url("https://pokeapi.co/api/v2/pokemon-species/448/"), 448)
        node, stage = fetch_species._find_node(
            {
                "species": {"name": "riolu"},
                "evolves_to": [{"species": {"name": "lucario"}, "evolves_to": []}],
            },
            "lucario",
        )
        self.assertIsNotNone(node)
        self.assertEqual(stage, 2)


    def test_15_eevee_casual_monday_acceptance_flow(self) -> None:
        d = init_profile(
            self.root,
            "eevee",
            "Eevee",
            "Eevee",
            role="Web Developer",
            difficulty_mode="casual",
            art_style="realistic_film",
            review_day="Monday",
            focus_areas=["web development"],
            created_date="2027-01-01",
        )
        prof, ach, _ = load_agent(d)
        # No false completion before tools actually run
        self.assertFalse(prof["onboarding"]["browser_verified"])
        self.assertFalse(prof["avatar"]["pose_spec"]["pose_verified"])
        self.assertFalse(prof["avatar"]["live_avatar"]["set"])
        self.assertEqual(prof["avatar"]["live_avatar"]["art_style"], "realistic_film")
        self.assertIsNone(prof["muse_space"]["space_id"])
        self.assertEqual(prof["muse_space"]["sync_status"], "ready_to_create")
        # Concrete seeded milestone checklist for web development
        self.assertEqual(len(ach["items"]), 1)
        self.assertIn("web development", ach["items"][0]["name"].lower())
        self.assertGreaterEqual(len(ach["items"][0]["criteria_checklist"]), 3)
        self.assertIn("HTML/CSS/JS", ach["items"][0]["criteria_checklist"][0]["label"])
        self.assertEqual(prof["progression"]["level"], 1)
        self.assertEqual(prof["progression"]["total_xp"], 0)
        self.assertEqual(prof["meta"]["review_day"], "Monday")

        # After real browser check, avatar.set, and artifact.create_web_static succeed:
        record_browser_verification(d, verified_url="https://www.pokemon.com/us/pokedex/eevee")
        confirm_live_avatar(
            d,
            source="avatar.set",
            art_style="realistic_film",
            reference_urls=["https://www.pokemon.com/us/pokedex/eevee"],
        )
        record_space_sync(d, space_id="eevee-pokedex-space", synced_date="2027-01-01")
        prof, _, _ = load_agent(d)
        self.assertTrue(prof["onboarding"]["browser_verified"])
        self.assertTrue(prof["avatar"]["pose_spec"]["pose_verified"])
        self.assertTrue(prof["avatar"]["live_avatar"]["set"])
        self.assertEqual(prof["avatar"]["live_avatar"]["reference_urls"], ["https://www.pokemon.com/us/pokedex/eevee"])
        self.assertEqual(prof["muse_space"]["space_id"], "eevee-pokedex-space")
        self.assertEqual(prof["muse_space"]["sync_status"], "synced")
        self.assertEqual(validate_profile(d), [])

    def test_16_master_csv_species_change_and_schedule(self) -> None:
        from pokedex_core import change_species, record_schedule_decision

        # Resolve Rowlet directly offline via data/pokemon_master.csv
        d = init_profile(self.root, "switch-test", "Sage", "Rowlet", focus_areas=["research"], created_date="2027-01-01")
        prof, ach, _ = load_agent(d)
        self.assertEqual(prof["avatar"]["dex_number"], 722)
        self.assertTrue(prof["evolution"]["can_evolve"])
        add_milestone(
            d,
            milestone_id="ms-keep-me",
            name="Real Verified Win",
            category="Research and discovery",
            description="Must survive species change.",
            completion_criteria="Verified.",
            xp_reward="major",
            status="verified",
            evidence="doc.md",
        )
        # Switch to Lucario — milestones, XP, and level MUST stay intact!
        res = change_species(d, "Lucario", approved_by="Trainer Alex")
        self.assertEqual(res["to_species"], "Lucario")
        self.assertEqual(res["dex_number"], 448)
        self.assertEqual(res["total_xp_preserved"], 50)
        prof, ach, _ = load_agent(d)
        self.assertEqual(prof["avatar"]["species"], "Lucario")
        self.assertFalse(prof["avatar"]["live_avatar"]["set"])
        self.assertEqual(len(ach["items"]), 2)
        self.assertEqual(prof["progression"]["total_xp"], 50)

        # Record weekly cron scheduling decision so agent won't re-ask
        sched = record_schedule_decision(d, decision="accepted", timezone_name="Asia/Kolkata", cron_expression="0 10 * * 0")
        self.assertEqual(sched["status"], "accepted")
        prof, _, _ = load_agent(d)
        self.assertEqual(prof["meta"]["weekly_review_schedule"]["timezone"], "Asia/Kolkata")
        self.assertEqual(validate_profile(d), [])


if __name__ == "__main__":
    unittest.main()
