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


def mail_fixture():
    data = fixture()
    snap = data["snapshot"]
    snap.update(source="gmail_sent", mailbox_profile_email="editor@example.invalid",
                search_query=date_plan(data["issue_date"])["gmail_search"]["query"], all_pages_read=True)
    for check in snap["day_checks"]:
        if check["status"] == "public_none":
            check["status"] = "sent_none"
    issue = snap["issues"][0]
    issue.update(message_id="synthetic-message", from_address="editor@example.invalid",
                 sent_at="2026-12-01T01:00:00+09:00", publication_status="sent",
                 attachment_inventory_complete=True,
                 attachments=[{"filename": "SYNTHETIC.md", "format": "md", "read_status": "complete",
                               "evidence": [evidence("https://example.invalid/attachment")]},
                              {"filename": "SYNTHETIC.hwpx", "format": "hwpx", "read_status": "inaccessible",
                               "equivalent_md": "SYNTHETIC.md"}])
    for item in issue["items"]:
        item["prior_use"] = "formal"
    return data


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

    def test_gmail_includes_all_authors_weekly_and_resent_old_issue(self):
        data = mail_fixture()
        issue = data["snapshot"]["issues"][0]
        issue.update(author_system="GPT", series="weekly", issue_date="2026-11-20",
                     sent_at="2026-11-30T15:00:00Z")
        issue["items"] = issue["items"][:1]
        out = evaluate(data)
        self.assertTrue(out["current_primary_review_satisfied"])
        self.assertEqual(out["coverage"]["item_count"], 1)
        self.assertEqual(out["coverage"]["excluded_issues"], [])

    def test_gmail_query_uses_epoch_kst_boundaries_without_recipient(self):
        plan = date_plan("2026-12-02")
        search = plan["gmail_search"]
        self.assertEqual(search["start_inclusive_epoch"], 1795878000)
        self.assertEqual(search["end_exclusive_epoch"], 1796223600)
        self.assertEqual(search["query"], "in:sent after:1795877999 before:1796223600")
        data = mail_fixture()
        data["snapshot"]["search_query"] += " to:editor@example.invalid"
        self.assertFalse(evaluate(data)["current_primary_review_satisfied"])

    def test_gmail_weekly_six_items_keep_their_ordinals(self):
        data = mail_fixture()
        issue = data["snapshot"]["issues"][0]
        issue["series"] = "weekly"
        template = issue["items"][0]
        issue["items"] = []
        for ordinal in range(1, 7):
            item = deepcopy(template)
            item.update(id=f"synthetic-weekly-{ordinal}", kind="watch", ordinal=ordinal)
            issue["items"].append(item)
        out = evaluate(data)
        self.assertTrue(out["current_primary_review_satisfied"])
        self.assertEqual(out["coverage"]["watch_count"], 6)

    def test_gmail_unsupported_historical_hwpx_is_excluded_without_gap(self):
        out = evaluate(mail_fixture())
        self.assertTrue(out["coverage"]["complete"])
        self.assertEqual(out["coverage"]["excluded_attachments"][0]["reason"], "중복 대조 제외(동일 내용의 MD 사용)")

    def test_gmail_truncated_md_or_missing_page_is_not_complete(self):
        data = mail_fixture()
        data["snapshot"]["issues"][0]["attachments"][0]["read_status"] = "partial"
        self.assertFalse(evaluate(data)["current_primary_review_satisfied"])

    def test_gmail_pdf_substitutes_for_missing_md_but_hwpx_alone_is_not_content(self):
        data = mail_fixture()
        attachments = data["snapshot"]["issues"][0]["attachments"]
        attachments[0].update(filename="SYNTHETIC.pdf", format="pdf")
        out = evaluate(data)
        self.assertTrue(out["current_primary_review_satisfied"])
        self.assertIn("PDF 사용", out["coverage"]["excluded_attachments"][0]["reason"])
        attachments.pop(0)
        out = evaluate(data)
        self.assertFalse(out["current_primary_review_satisfied"])
        self.assertTrue(any("report_content_not_read" in x for x in out["coverage"]["gaps"]))
        data = mail_fixture()
        data["snapshot"]["all_pages_read"] = False
        self.assertFalse(evaluate(data)["current_primary_review_satisfied"])

    def test_gmail_profile_and_actual_sender_must_be_confirmed(self):
        data = mail_fixture()
        data["snapshot"]["mailbox_profile_email"] = "other@example.invalid"
        self.assertFalse(evaluate(data)["current_primary_review_satisfied"])
        data = mail_fixture()
        data["snapshot"]["issues"][0]["from_address"] = "other@example.invalid"
        self.assertFalse(evaluate(data)["current_primary_review_satisfied"])

    def test_gmail_formal_same_original_is_excluded(self):
        data = mail_fixture()
        data["candidates"] = [candidate(doi="10.1234/synthetic-brief")]
        self.assertEqual(evaluate(data)["candidates"][0]["status"], "exclude_duplicate")

    def test_gmail_prior_summary_requires_evidenced_deepening_disclosure(self):
        data = mail_fixture()
        prior = data["snapshot"]["issues"][0]["items"][0]
        prior["prior_use"] = "detailed_summary"
        new = candidate(doi="10.1234/synthetic-brief")
        new["relationships"] = [relationship(i) for i in data["snapshot"]["issues"][0]["items"][1:]]
        data["candidates"] = [new]
        result = evaluate(data)["candidates"][0]
        self.assertEqual(result["status"], "review_required")
        self.assertEqual(result["newness"], "deepening_of_prior_summary")
        new["reuse_disclosure"] = {"classification": "deepening", "prior_item_ids": [prior["id"]],
                                  "added_value": "SYNTHETIC comparison of additional implementation clauses.",
                                  "reviewer": "fixture", "reviewed_at": "2026-12-01T12:00:00+09:00",
                                  "evidence": [evidence(new["sources"][0]["url"], "candidate"), evidence(prior["sources"][0]["url"], "prior")]}
        result = evaluate(data)["candidates"][0]
        self.assertEqual(result["status"], "eligible_in_checked_scope")
        self.assertTrue(result["disclosure_required"])
        self.assertNotEqual(result["newness"], "new")

    def test_gmail_candidate_list_is_not_formal_publication(self):
        data = mail_fixture()
        data["snapshot"]["issues"][0]["items"][0]["prior_use"] = "candidate_list"
        new = candidate(doi="10.1234/synthetic-brief")
        new["relationships"] = [relationship(i) for i in data["snapshot"]["issues"][0]["items"][1:]]
        data["candidates"] = [new]
        result = evaluate(data)["candidates"][0]
        self.assertEqual(result["status"], "eligible_in_checked_scope")
        self.assertEqual(result["newness"], "previously_listed")

    def test_legacy_website_alone_does_not_satisfy_current_primary_review(self):
        out = evaluate(fixture())
        self.assertTrue(out["coverage"]["complete"])
        self.assertFalse(out["current_primary_review_satisfied"])

    def test_auxiliary_website_failure_does_not_override_complete_gmail(self):
        data = mail_fixture()
        data["snapshot"]["website_auxiliary"] = {"status": "inaccessible"}
        self.assertTrue(evaluate(data)["current_primary_review_satisfied"])

    def test_configured_account_is_independent_of_observed_profile_and_sender(self):
        data = mail_fixture()
        self.assertTrue(evaluate(data, expected_mailbox="EDITOR@example.invalid")["current_primary_review_satisfied"])
        data["candidates"] = [candidate(doi="10.1234/synthetic-brief")]
        wrong_account = evaluate(data, expected_mailbox="different@example.invalid")
        self.assertFalse(wrong_account["current_primary_review_satisfied"])
        self.assertEqual(wrong_account["coverage"]["item_count"], 0)
        self.assertEqual(wrong_account["candidates"][0]["status"], "unassessed_missing_coverage")
        data["snapshot"]["mailbox_profile_email"] = ""
        self.assertFalse(evaluate(data)["current_primary_review_satisfied"])

    def test_hwpx_with_unrelated_md_needs_its_corresponding_md_or_pdf(self):
        data = mail_fixture()
        attachments = data["snapshot"]["issues"][0]["attachments"]
        attachments[0]["filename"] = "Unrelated.md"
        self.assertFalse(evaluate(data)["current_primary_review_satisfied"])
        pdf = dict(attachments[0], filename="Verified edition.pdf", format="pdf")
        attachments.append(pdf)
        attachments[1]["equivalent_pdf"] = pdf["filename"]
        result = evaluate(data)
        self.assertTrue(result["current_primary_review_satisfied"])
        self.assertEqual(result["coverage"]["excluded_attachments"][0]["equivalent_file"], pdf["filename"])

    def test_later_mail_does_not_enter_an_earlier_same_day_observation(self):
        data = mail_fixture()
        data["snapshot"]["observed_at"] = "2026-12-01T00:59:59+09:00"
        result = evaluate(data)["coverage"]
        self.assertEqual(result["issue_count"], 0)
        self.assertIn("after_observation", [i["reason"] for i in result["excluded_issues"]])

    def test_explicit_mail_window_keeps_the_original_collection_plan(self):
        data = mail_fixture()
        custom = {"start": "2026-11-30", "end": "2026-12-01"}
        data["duplicate_date_range"] = custom
        plan = date_plan(data["issue_date"], duplicate_date_range=custom)
        self.assertEqual(plan["collection_dates"], ["2026-11-30"])
        self.assertEqual(plan["duplicate_dates"], ["2026-11-30", "2026-12-01"])
        snap = data["snapshot"]
        snap["search_query"] = plan["gmail_search"]["query"]
        snap["day_checks"] = [d for d in snap["day_checks"] if d["date"] in plan["duplicate_dates"]]
        self.assertTrue(evaluate(data)["current_primary_review_satisfied"])
        for invalid in ({"start": "2026-12-02", "end": "2026-12-01"},
                        {"start": "2026-11-30", "end": "2026-12-02"}):
            with self.assertRaises(ValueError):
                date_plan(data["issue_date"], duplicate_date_range=invalid)


if __name__ == "__main__":
    unittest.main()
