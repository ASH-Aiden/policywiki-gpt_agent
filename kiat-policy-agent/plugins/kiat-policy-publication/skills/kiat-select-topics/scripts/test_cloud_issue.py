"""Synthetic fixtures only: these are never KIAT publication candidates."""
from copy import deepcopy
import json
from pathlib import Path
import unittest

from cloud_issue import canonical_doi, canonical_url, date_plan, evaluate, issue_date_at

HERE = Path(__file__).resolve().parent


def fixture():
    return json.loads((HERE / "fixtures" / "synthetic_complete.json").read_text(encoding="utf-8"))


def evidence(url, side=None):
    record = {"url": url, "locator": "Synthetic fixture paragraph 1", "statement": "Synthetic statement for bookkeeping test only.",
              "observed_at": "2026-12-01T12:00:00+09:00", "method": "user_file", "basis": "primary_source"}
    if side:
        record["side"] = side
    return record


def candidate(url="https://example.invalid/new-policy", doi=None, version=None):
    source = {"url": url, "role": "primary", "identity_scope": "document", "evidence": [evidence(url)]}
    if doi:
        source["doi"] = doi
    if version:
        source["version"] = version
    return {"id": "synthetic-candidate", "title": "SYNTHETIC new policy", "sources": [source], "relationships": []}


def relationship(prior, relation="unrelated", **extras):
    record = {"prior_item_id": prior["id"], "relation": relation,
              "reason": "Synthetic explicit comparison, not an inferred similarity score.",
              "reviewer": "fixture", "reviewed_at": "2026-12-01T12:00:00+09:00",
              "evidence": [evidence("https://example.invalid/new-policy", "candidate"), evidence(prior["sources"][0]["url"], "prior")]}
    record.update(extras)
    return record


class CloudIssueTests(unittest.TestCase):
    def test_monday_uses_friday_sunday_and_four_calendar_dedupe_days(self):
        plan = date_plan("2026-11-30")
        self.assertEqual(plan["collection_dates"], ["2026-11-27", "2026-11-28", "2026-11-29"])
        self.assertEqual(plan["duplicate_dates"], ["2026-11-27", "2026-11-28", "2026-11-29", "2026-11-30"])

    def test_tuesday_preserves_requested_november30(self):
        plan = date_plan("2026-12-01", ["2026-11-30"])
        self.assertFalse(plan["manual_override"])
        self.assertEqual(plan["duplicate_dates"], ["2026-11-28", "2026-11-29", "2026-11-30", "2026-12-01"])

    def test_kst_date_crosses_utc_day(self):
        self.assertEqual(issue_date_at("2026-11-30T15:00:00Z"), "2026-12-01")
        with self.assertRaises(ValueError):
            issue_date_at("2026-12-01T00:00:00")

    def test_weekend_requires_explicit_manual_collection_dates(self):
        with self.assertRaises(ValueError):
            date_plan("2026-11-29")
        self.assertTrue(date_plan("2026-11-29", ["2026-11-28"])["manual_override"])

    def test_tracking_removed_but_document_keys_retained(self):
        value = "https://EXAMPLE.invalid:443/View?indexId=1988&utm_source=x&lang=ja&fbclid=y#table2"
        self.assertEqual(canonical_url(value), "https://example.invalid/View?indexId=1988&lang=ja")
        self.assertNotEqual(canonical_url(value), canonical_url("https://example.invalid/View?indexId=1989&lang=ja"))
        self.assertNotEqual(canonical_url("https://example.invalid/View"), canonical_url("https://example.invalid/view"))
        self.assertIn("part=2&part=1", canonical_url("https://example.invalid/view?part=2&part=1&utm_source=x"))

    def test_doi_normalization(self):
        self.assertEqual(canonical_doi("https://doi.org/10.1234/ABCDE"), "10.1234/abcde")
        with self.assertRaises(ValueError):
            canonical_doi("made-up")

    def test_all_brief_and_watch_items_included(self):
        out = evaluate(fixture())
        self.assertTrue(out["coverage"]["complete"])
        self.assertEqual((out["coverage"]["claude_issue_count"], out["coverage"]["brief_count"], out["coverage"]["watch_count"]), (1, 1, 2))

    def test_same_doi_cross_type_excluded(self):
        data = fixture()
        new = candidate(doi="https://doi.org/10.1234/SYNTHETIC-BRIEF")
        new["intended_kind"] = "watch"
        data["candidates"] = [new]
        result = evaluate(data)["candidates"][0]
        self.assertEqual(result["status"], "exclude_duplicate")
        self.assertEqual(result["matches"][0]["prior_item_id"], "synthetic-brief")

    def test_gpt_and_domestic_are_excluded_without_overriding_claude(self):
        data = fixture()
        for author, series, ident in [("GPT", "international", "gpt-issue"), ("Claude", "domestic", "domestic-issue")]:
            issue = deepcopy(data["snapshot"]["issues"][0])
            issue.update(id=ident, author_system=author, series=series)
            data["snapshot"]["issues"].append(issue)
        out = evaluate(data)
        self.assertTrue(out["coverage"]["complete"])
        self.assertEqual(out["coverage"]["item_count"], 3)
        self.assertEqual({x["reason"] for x in out["coverage"]["excluded_issues"]}, {"GPT_author", "domestic_series"})

    def test_different_identifiers_do_not_automatically_clear_semantics(self):
        data = fixture()
        data["candidates"] = [candidate()]
        result = evaluate(data)["candidates"][0]
        self.assertEqual(result["status"], "review_required")
        self.assertEqual(len(result["review_needed"]), 3)

    def test_evidenced_followup_can_resolve_version_ambiguity(self):
        data = fixture()
        prior = data["snapshot"]["issues"][0]["items"][0]
        prior["sources"][0].pop("doi")
        prior["sources"][0].update(document_id={"namespace": "Test issuer", "value": "Law-12"}, version="v1")
        new = candidate(version="v2")
        new["sources"][0]["document_id"] = {"namespace": "Test issuer", "value": "Law-12"}
        new["relationships"] = [relationship(item) for item in data["snapshot"]["issues"][0]["items"]]
        new["relationships"][0] = relationship(prior, "distinct_followup", change_summary="Synthetic v2 introduces a new implementation date.", changed_dimensions=["implementation_schedule"])
        data["candidates"] = [new]
        result = evaluate(data)["candidates"][0]
        self.assertEqual(result["status"], "eligible_in_checked_scope")

    def test_followup_without_both_source_sides_is_held(self):
        data = fixture()
        new = candidate()
        new["relationships"] = [relationship(item) for item in data["snapshot"]["issues"][0]["items"]]
        new["relationships"][0].update(relation="distinct_followup", change_summary="Synthetic claim", changed_dimensions=["new_data"])
        new["relationships"][0]["evidence"].pop()
        data["candidates"] = [new]
        self.assertEqual(evaluate(data)["candidates"][0]["status"], "hold")

    def test_same_announcement_at_another_url_is_excluded_with_evidence(self):
        data = fixture()
        new = candidate()
        new["relationships"] = [relationship(data["snapshot"]["issues"][0]["items"][2], "same_announcement")]
        data["candidates"] = [new]
        result = evaluate(data)["candidates"][0]
        self.assertEqual(result["status"], "exclude_duplicate")
        self.assertIn("reviewed_same_announcement", result["matches"][0]["basis"])

    def test_inaccessible_is_incomplete_not_no_duplicates(self):
        data = fixture()
        data["snapshot"]["day_checks"][0]["status"] = "inaccessible"
        new = candidate()
        new["relationships"] = [relationship(item) for item in data["snapshot"]["issues"][0]["items"]]
        data["candidates"] = [new]
        out = evaluate(data)
        self.assertFalse(out["coverage"]["complete"])
        self.assertFalse(out["no_duplicates_claim_allowed"])
        self.assertTrue(out["collection_may_continue"])
        self.assertEqual(out["candidates"][0]["status"], "eligible_in_checked_scope")
        self.assertTrue(out["candidates"][0]["requires_coverage_disclosure"])

    def test_all_inaccessible_produces_unassessed_status(self):
        data = fixture()
        data["snapshot"]["issues"] = []
        data["snapshot"]["index_status"] = "inaccessible"
        for day in data["snapshot"]["day_checks"]:
            day.update(status="inaccessible", issue_ids=[])
        data["candidates"] = [candidate()]
        out = evaluate(data)
        self.assertEqual(out["candidates"][0]["status"], "unassessed_missing_coverage")
        self.assertTrue(out["collection_may_continue"])

    def test_only_uncertain_candidate_is_held(self):
        data = fixture()
        good = candidate()
        good["relationships"] = [relationship(item) for item in data["snapshot"]["issues"][0]["items"]]
        uncertain = deepcopy(good)
        uncertain["id"] = "uncertain"
        uncertain["relationships"][0] = {"prior_item_id": "synthetic-brief", "relation": "unclear", "reason": "Need actual policy-version evidence"}
        data["candidates"] = [good, uncertain]
        self.assertEqual([x["status"] for x in evaluate(data)["candidates"]], ["eligible_in_checked_scope", "hold"])

    def test_missing_watch_marks_coverage_partial(self):
        data = fixture()
        data["snapshot"]["issues"][0]["items"].pop()
        self.assertFalse(evaluate(data)["coverage"]["complete"])

    def test_public_none_cannot_hide_known_issue(self):
        data = fixture()
        data["snapshot"]["day_checks"][-1]["status"] = "public_none"
        self.assertFalse(evaluate(data)["coverage"]["complete"])

    def test_snapshot_fingerprint_reports_change_and_unknown_site_update(self):
        data = fixture()
        first = evaluate(data)
        data["previous_snapshot_digest"] = first["coverage"]["snapshot_digest"]
        self.assertFalse(evaluate(data)["coverage"]["snapshot_changed_since_previous"])
        data["snapshot"]["recorded_at"] = "2026-12-01T12:01:00+09:00"
        out = evaluate(data)
        self.assertTrue(out["coverage"]["snapshot_changed_since_previous"])
        self.assertEqual(out["coverage"]["content_updated_at_status"], "not_exposed")

    def test_candidate_link_from_index_only_is_not_primary_evidence(self):
        data = fixture()
        new = candidate()
        new["sources"][0]["evidence"][0]["basis"] = "publication_index"
        data["candidates"] = [new]
        self.assertEqual(evaluate(data)["candidates"][0]["status"], "hold")


if __name__ == "__main__":
    unittest.main()
