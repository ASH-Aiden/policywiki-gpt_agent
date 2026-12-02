#!/usr/bin/env python3
"""Offline, stdlib-only KIAT issue/date and evidence-led duplication checks.

This module does not fetch, authenticate, send, publish, score topics, or certify
source truth. Evidence records must come from actual source review. It deliberately
does not change the user's source-reading, length, or three-day supplement rules.
"""
from __future__ import annotations

import argparse
from datetime import date, datetime, timedelta, timezone
from email.utils import parseaddr
import hashlib
import json
from pathlib import Path
import re
import sys
import unicodedata
from urllib.parse import parse_qsl, unquote, urlencode, urlsplit, urlunsplit

KST = timezone(timedelta(hours=9), "Asia/Seoul")
TRACKING_KEYS = {"fbclid", "gclid", "dclid", "msclkid", "mc_cid", "mc_eid", "_ga", "igshid"}
DAY_STATUSES = {"public_none", "sent_none", "accessible", "partial", "inaccessible"}
PRIOR_USES = {"candidate_list", "detailed_summary", "formal"}
METHODS = {"browser", "web", "connector", "user_file", "local_verified_copy"}
CHANGE_DIMENSIONS = {"legal_effect", "scope", "funding", "implementation_schedule", "technical_method", "new_data", "new_results"}


def iso_day(value: str) -> date:
    parsed = date.fromisoformat(value)
    if parsed.isoformat() != value:
        raise ValueError("Dates must use YYYY-MM-DD")
    return parsed


def aware_timestamp(value: str) -> datetime:
    if not isinstance(value, str):
        raise ValueError("An ISO timestamp with timezone is required")
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError("A timestamp must include its timezone")
    return parsed


def issue_date_at(timestamp: str) -> str:
    return aware_timestamp(timestamp).astimezone(KST).date().isoformat()


def gmail_search(dates: list[str]) -> dict:
    start = int(datetime.combine(iso_day(dates[0]), datetime.min.time(), KST).timestamp())
    end = int(datetime.combine(iso_day(dates[-1]) + timedelta(days=1), datetime.min.time(), KST).timestamp())
    return {"start_inclusive_epoch": start, "end_exclusive_epoch": end,
            "query": f"in:sent after:{start - 1} before:{end}"}


def date_plan(issue_date: str, collection_dates: list[str] | None = None,
              duplicate_date_range: dict | None = None) -> dict:
    """D stays fixed on resume; duplicate scope uses calendar days, including D."""
    day = iso_day(issue_date)
    if day.weekday() == 0:
        regular = [(day - timedelta(days=n)).isoformat() for n in (3, 2, 1)]
    elif day.weekday() < 5:
        regular = [(day - timedelta(days=1)).isoformat()]
    else:
        regular = []
    requested = regular if collection_dates is None else collection_dates
    if not requested:
        raise ValueError("A weekend manual run requires explicit collection_dates")
    for value in requested:
        iso_day(value)
    if len(requested) != len(set(requested)):
        raise ValueError("collection_dates contains duplicates")
    if any(value >= issue_date for value in requested):
        raise ValueError("collection_dates must precede issue_date")
    start, end = day - timedelta(days=3), day
    if duplicate_date_range is not None:
        start = iso_day(duplicate_date_range["start"])
        end = iso_day(duplicate_date_range["end"])
        if not start <= end <= day:
            raise ValueError("Duplicate review dates must be ordered and end on or before the issue date")
    duplicate_dates = [(start + timedelta(days=n)).isoformat() for n in range((end - start).days + 1)]
    return {
        "timezone": "Asia/Seoul", "issue_date": issue_date,
        "regular_collection_dates": regular, "collection_dates": sorted(requested),
        "manual_override": sorted(requested) != regular,
        "duplicate_dates": duplicate_dates, "gmail_search": gmail_search(duplicate_dates),
        "supplement_rule": "User instructions govern: preceding three calendar days; Monday Friday-Sunday. This helper does not expand the window.",
    }


def canonical_url(value: str) -> str:
    """Remove known trackers, keeping content-bearing query keys and path case."""
    if not isinstance(value, str):
        raise ValueError("URL must be a string")
    parsed = urlsplit(value.strip())
    if parsed.scheme.lower() not in {"http", "https"} or not parsed.hostname:
        raise ValueError("An absolute HTTP(S) source URL is required")
    if parsed.username is not None or parsed.password is not None:
        raise ValueError("Credential-bearing URLs are not accepted")
    host = parsed.hostname.lower()
    if ":" in host:
        host = "[" + host + "]"
    port = parsed.port
    scheme = parsed.scheme.lower()
    netloc = host if port is None or (scheme, port) in {("http", 80), ("https", 443)} else f"{host}:{port}"
    pairs = [(k, v) for k, v in parse_qsl(parsed.query, keep_blank_values=True)
             if not k.lower().startswith("utm_") and k.lower() not in TRACKING_KEYS]
    return urlunsplit((scheme, netloc, parsed.path or "/", urlencode(sorted(pairs, key=lambda pair: pair[0])), ""))


def canonical_doi(value: str | None) -> str | None:
    if not value:
        return None
    value = value.strip()
    parsed = urlsplit(value)
    if parsed.hostname and parsed.hostname.lower() in {"doi.org", "dx.doi.org"}:
        value = unquote(parsed.path.lstrip("/"))
    else:
        value = re.sub(r"^doi:\s*", "", value, flags=re.I)
    if not re.fullmatch(r"10\.\d{4,9}/\S+", value, re.I):
        raise ValueError("Invalid DOI; do not infer an identifier from a title")
    return value.casefold()


def evidence_errors(evidence: object, sides: bool = False) -> list[str]:
    if not isinstance(evidence, list) or not evidence:
        return ["evidence_missing"]
    errors = []
    for pos, entry in enumerate(evidence):
        if not isinstance(entry, dict):
            errors.append(f"evidence_{pos}_not_object")
            continue
        for key in ("url", "locator", "statement", "observed_at", "method", "basis"):
            if not isinstance(entry.get(key), str) or not entry[key].strip():
                errors.append(f"evidence_{pos}_{key}_missing")
        try:
            canonical_url(entry.get("url"))
            aware_timestamp(entry.get("observed_at"))
        except (ValueError, TypeError):
            errors.append(f"evidence_{pos}_url_or_time_invalid")
        if entry.get("method") not in METHODS:
            errors.append(f"evidence_{pos}_method_invalid")
        if entry.get("basis") not in {"primary_source", "publication_reference", "publication_body", "publication_index"}:
            errors.append(f"evidence_{pos}_basis_invalid")
    if sides and {e.get("side") for e in evidence if isinstance(e, dict)} != {"candidate", "prior"}:
        errors.append("comparison_requires_candidate_and_prior_evidence")
    return errors


def source_identity(source: dict) -> dict:
    url = canonical_url(source["url"])
    doi = canonical_doi(source.get("doi"))
    if doi is None and urlsplit(url).hostname in {"doi.org", "dx.doi.org"}:
        doi = canonical_doi(url)
    doc = source.get("document_id")
    normalized_doc = None
    if doc:
        if not isinstance(doc, dict) or not doc.get("namespace") or not doc.get("value"):
            raise ValueError("document_id requires issuer namespace and value")
        normalized_doc = ":".join(unicodedata.normalize("NFKC", doc[k]).strip().casefold() for k in ("namespace", "value"))
    version = str(source.get("version") or "").strip() or None
    return {"url": url, "doi": doi, "document_id": normalized_doc,
            "version": version, "identity_scope": source.get("identity_scope")}


def source_errors(source: object, candidate: bool = False) -> list[str]:
    if not isinstance(source, dict):
        return ["source_not_object"]
    errors = evidence_errors(source.get("evidence"))
    try:
        source_identity(source)
    except (KeyError, ValueError, TypeError, AttributeError):
        errors.append("source_identifier_invalid")
    if source.get("role") != "primary":
        errors.append("source_role_must_be_primary")
    if source.get("identity_scope") not in {"document", "collection", "unknown"}:
        errors.append("source_identity_scope_missing")
    if candidate and not any(e.get("basis") == "primary_source" for e in source.get("evidence", []) if isinstance(e, dict)):
        errors.append("candidate_requires_actual_primary_source_evidence")
    return errors


def compare_identity(left: dict, right: dict) -> tuple[list[str], list[str]]:
    a, b = source_identity(left), source_identity(right)
    exact, unclear = [], []
    if a["doi"] and a["doi"] == b["doi"]:
        exact.append("same_doi")
    versions_differ = a["version"] != b["version"] and bool(a["version"] or b["version"])
    if a["document_id"] and a["document_id"] == b["document_id"]:
        (unclear if versions_differ else exact).append("document_version_needs_review" if versions_differ else "same_document_id")
    if a["url"] == b["url"]:
        conflicting_ids = any(a[k] and b[k] and a[k] != b[k] for k in ("doi", "document_id"))
        if conflicting_ids:
            unclear.append("same_url_conflicting_identifiers")
        elif versions_differ:
            unclear.append("same_url_version_needs_review")
        elif a["identity_scope"] == b["identity_scope"] == "document":
            exact.append("same_canonical_document_url")
        else:
            unclear.append("shared_url_not_confirmed_as_one_document")
    return exact, unclear


def historical_counterpart(attachment: dict, readable: dict[str, list[str]]) -> tuple[str, str] | None:
    """Look up the corresponding full MD/PDF, using the recorded name or a matching report filename."""
    stem = Path(attachment.get("filename", "")).stem.casefold()
    for fmt, names in readable.items():
        declared = attachment.get("equivalent_" + fmt)
        if declared:
            matches = [name for name in names if name == declared]
        else:
            matches = [name for name in names if Path(name).stem.casefold() == stem]
        if len(matches) == 1:
            return fmt, matches[0]
    return None


def assess_snapshot(snapshot: dict, dates: list[str], previous_digest: str | None = None,
                    expected_mailbox: str | None = None) -> tuple[dict, list[dict]]:
    gaps, exclusions, scoped = [], [], []
    source = snapshot.get("source", "policywiki")
    if source not in {"gmail_sent", "policywiki"}:
        raise ValueError("snapshot.source must be gmail_sent or policywiki")
    mailbox = source == "gmail_sent"
    canonical_url(snapshot["index_url"])
    observed_at = aware_timestamp(snapshot["observed_at"])
    aware_timestamp(snapshot["recorded_at"])
    updated_at = snapshot.get("content_updated_at")
    if updated_at is not None:
        aware_timestamp(updated_at)
    if snapshot.get("index_status") != "complete":
        gaps.append("index_not_complete")
    gaps += ["index_" + error for error in evidence_errors(snapshot.get("index_evidence"))]
    if mailbox:
        profile = str(snapshot.get("mailbox_profile_email") or "").strip().casefold()
        profile_confirmed = bool(re.fullmatch(r"[^@\s<>]+@[^@\s<>]+", profile)) and (
            expected_mailbox is None or profile == expected_mailbox.strip().casefold())
        if not profile_confirmed:
            gaps.append("gmail_profile_not_confirmed")
        if snapshot.get("all_pages_read") is not True:
            gaps.append("gmail_result_pages_incomplete")
        if " ".join(str(snapshot.get("search_query", "")).split()) != gmail_search(dates)["query"]:
            gaps.append("gmail_query_must_cover_full_kst_window_without_recipient_or_title_filter")
    ids = set()
    for issue in snapshot.get("issues", []):
        ident = issue.get("id")
        if not ident or ident in ids:
            gaps.append("missing_or_duplicate_issue_id")
            continue
        ids.add(ident)
        issue = dict(issue)
        if mailbox:
            try:
                sent_at = aware_timestamp(issue.get("sent_at"))
                issue["scope_date"] = sent_at.astimezone(KST).date().isoformat()
            except (ValueError, TypeError):
                gaps.append(f"{ident}:sent_at_missing_or_invalid")
                continue
            if sent_at > observed_at:
                exclusions.append({"issue_id": ident, "reason": "after_observation"})
                continue
            if not profile_confirmed:
                exclusions.append({"issue_id": ident, "reason": "gmail_profile_not_confirmed"})
                continue
            if not issue.get("message_id") or parseaddr(str(issue.get("from_address", "")))[1].casefold() != profile:
                gaps.append(f"{ident}:message_id_or_sender_unconfirmed")
                exclusions.append({"issue_id": ident, "reason": "message_id_or_sender_unconfirmed"})
                continue
            if issue.get("publication_status") != "sent":
                gaps.append(f"{ident}:sent_status_unconfirmed")
                continue
        else:
            issue["scope_date"] = issue.get("issue_date")
        if issue["scope_date"] not in dates:
            exclusions.append({"issue_id": ident, "reason": "outside_calendar_window"})
        elif mailbox:
            scoped.append(issue)
        elif issue.get("series") == "domestic":
            exclusions.append({"issue_id": ident, "reason": "domestic_series"})
        elif issue.get("author_system") == "GPT":
            exclusions.append({"issue_id": ident, "reason": "GPT_author"})
        elif issue.get("author_system") != "Claude":
            gaps.append(f"{ident}:author_unconfirmed")
        elif issue.get("publication_status") != "public":
            exclusions.append({"issue_id": ident, "reason": "not_public"})
        else:
            scoped.append(issue)
    checks = snapshot.get("day_checks", [])
    day_log = []
    for day in dates:
        matches = [c for c in checks if c.get("date") == day]
        actual = {i["id"] for i in scoped if i.get("scope_date") == day}
        if len(matches) != 1:
            gaps.append(f"{day}:day_check_missing_or_duplicated")
            day_log.append({"date": day, "status": "inaccessible", "issue_count": len(actual)})
            continue
        check = matches[0]
        status = check.get("status")
        if status not in DAY_STATUSES:
            gaps.append(f"{day}:status_invalid")
        if mailbox and status == "public_none":
            gaps.append(f"{day}:use_sent_none_for_gmail")
        if status in {"partial", "inaccessible"}:
            gaps.append(f"{day}:{status}")
        if evidence_errors(check.get("evidence")):
            gaps.append(f"{day}:status_evidence_invalid")
        declared = check.get("issue_ids", [])
        if set(declared) != actual or len(declared) != len(set(declared)):
            gaps.append(f"{day}:listed_issue_ids_do_not_match_scoped_issues")
        if status in {"public_none", "sent_none"} and actual:
            gaps.append(f"{day}:none_status_contradicts_observed_issue")
        if status == "accessible" and not actual:
            gaps.append(f"{day}:accessible_without_issue")
        day_log.append({"date": day, "status": status, "issue_count": len(actual),
                        "claude_issue_count": sum(i.get("author_system") == "Claude" and i["scope_date"] == day for i in scoped)})
    items, item_ids = [], set()
    excluded_attachments = []
    for issue in scoped:
        ident = issue["id"]
        if issue.get("detail_status") != "complete" or issue.get("item_list_complete") is not True:
            gaps.append(f"{ident}:detail_or_item_list_incomplete")
        for key in ("author_evidence", "publication_evidence"):
            if evidence_errors(issue.get(key)):
                gaps.append(f"{ident}:{key}_invalid")
        if mailbox:
            attachments = issue.get("attachments")
            if issue.get("attachment_inventory_complete") is not True or not isinstance(attachments, list):
                gaps.append(f"{ident}:attachment_inventory_incomplete")
            readable = {"md": [], "pdf": []}
            for record in attachments or []:
                fmt = record.get("format")
                if (fmt in readable and record.get("filename") and record.get("read_status") == "complete"
                        and not evidence_errors(record.get("evidence"))):
                    readable[fmt].append(record["filename"])
            for attachment in attachments or []:
                name = attachment.get("filename", "")
                kind = attachment.get("format")
                if kind == "hwpx":
                    counterpart = historical_counterpart(attachment, readable)
                    entry = {"issue_id": ident, "filename": name}
                    if counterpart:
                        fmt, used_name = counterpart
                        entry.update(reason=f"중복 대조 제외(동일 내용의 {fmt.upper()} 사용)", equivalent_file=used_name)
                    else:
                        entry["reason"] = "중복 대조 제외(대응 MD/PDF 내용 공백 별도 기록)"
                        gaps.append(f"{ident}:{name}:historical_report_content_not_read_from_md_or_pdf")
                    excluded_attachments.append(entry)
                elif kind in {"md", "pdf"}:
                    if attachment.get("read_status") != "complete" or evidence_errors(attachment.get("evidence")):
                        gaps.append(f"{ident}:{name}:attachment_full_text_not_verified")
                elif not attachment.get("exclusion_reason"):
                    gaps.append(f"{ident}:{name}:attachment_format_or_exclusion_unconfirmed")
        issue_items = issue.get("items", [])
        if not mailbox and (sum(item.get("kind") == "brief" for item in issue_items) != 1 or sorted(item.get("ordinal", 0) for item in issue_items if item.get("kind") == "watch") != [1, 2]):
            gaps.append(f"{ident}:expected_one_brief_two_watches_not_accounted_for")
        for item in issue_items:
            item = dict(item)
            item_id = item.get("id")
            if not item_id or item_id in item_ids:
                gaps.append(f"{ident}:missing_or_duplicate_item_id")
                continue
            item_ids.add(item_id)
            source_list = item.get("sources", [])
            source_problems = [f"source_{p}:{problem}" for p, source in enumerate(source_list) for problem in source_errors(source)]
            if not source_list:
                source_problems.append("source_missing")
            body_problems = evidence_errors(item.get("body_evidence"))
            complete = item.get("body_status") == "complete" and not body_problems and not source_problems
            prior_use = item.get("prior_use") if mailbox else item.get("prior_use", "formal")
            if prior_use not in PRIOR_USES:
                complete = False
                gaps.append(f"{item_id}:prior_use_unconfirmed")
            if not complete:
                gaps.append(f"{item_id}:body_or_source_evidence_incomplete")
            item.update({"issue_id": ident, "issue_date": issue["issue_date"], "prior_use": prior_use,
                         "scope_date": issue["scope_date"], "reviewable": complete,
                         "source_problems": source_problems})
            items.append(item)
    digest = hashlib.sha256(json.dumps(snapshot, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    coverage = {
        "complete": not gaps, "source": source, "primary_mail_review_complete": mailbox and not gaps,
        "scope": (f"Related sent mail: all authors, daily/weekly/resends; KST sent dates {dates[0]} through {dates[-1]}" if mailbox
                  else f"Legacy auxiliary PolicyWiki: Claude public issues; {dates[0]} through {dates[-1]}"),
        "observed_at": observed_at.isoformat(), "content_updated_at": updated_at,
        "content_updated_at_status": "not_exposed" if updated_at is None else "reported_by_publisher",
        "snapshot_digest": digest, "snapshot_changed_since_previous": None if not previous_digest else digest != previous_digest,
        "day_log": day_log, "issue_count": len(scoped),
        "claude_issue_count": sum(i.get("author_system") == "Claude" for i in scoped), "item_count": len(items),
        "brief_count": sum(item.get("kind") == "brief" for item in items),
        "watch_count": sum(item.get("kind") == "watch" for item in items),
        "fully_reviewable_item_count": sum(item["reviewable"] for item in items),
        "issues": [{"id": i["id"], "issue_date": i["issue_date"], "item_ids": [x.get("id") for x in i.get("items", [])]} for i in scoped],
        "excluded_issues": exclusions, "excluded_attachments": excluded_attachments, "gaps": gaps,
    }
    return coverage, items


def relationship_errors(relation: dict) -> list[str]:
    kind = relation.get("relation")
    if kind == "unclear":
        return [] if relation.get("reason") else ["unclear_reason_missing"]
    if kind not in {"same_announcement", "distinct_followup", "unrelated"}:
        return ["relationship_invalid"]
    errors = evidence_errors(relation.get("evidence"), sides=True)
    if not relation.get("reviewer"):
        errors.append("reviewer_missing")
    try:
        aware_timestamp(relation.get("reviewed_at"))
    except (ValueError, TypeError):
        errors.append("reviewed_at_invalid")
    if not relation.get("reason"):
        errors.append("comparison_reason_missing")
    if kind == "distinct_followup":
        if not relation.get("change_summary"):
            errors.append("followup_change_summary_missing")
        dimensions = relation.get("changed_dimensions", [])
        if not dimensions or not set(dimensions) <= CHANGE_DIMENSIONS:
            errors.append("followup_changed_dimensions_missing_or_invalid")
    return errors


def assess_candidate(candidate: dict, items: list[dict], coverage: dict) -> dict:
    result = {"candidate_id": candidate.get("id"), "title": candidate.get("title"),
              "status": None, "matches": [], "holds": [], "review_needed": [],
              "reviewed_relationships": [], "unread_prior_items": [], "prior_mentions": [],
              "newness": "not_determined", "disclosure_required": False,
              "coverage_complete": coverage["complete"], "requires_coverage_disclosure": not coverage["complete"]}
    sources = candidate.get("sources", [])
    source_problems = [f"source_{p}:{error}" for p, source in enumerate(sources) for error in source_errors(source, candidate=True)]
    if not sources:
        source_problems.append("source_missing")
    if not candidate.get("id") or not candidate.get("title"):
        source_problems.append("candidate_id_or_title_missing")
    if source_problems:
        result["holds"].append({"reason": "candidate_source_evidence_invalid", "details": source_problems})
        result["status"] = "hold"
        return result
    relations = candidate.get("relationships", [])
    known_ids = {item["id"] for item in items}
    if any(rel.get("prior_item_id") not in known_ids for rel in relations):
        result["holds"].append({"reason": "relationship_references_unscoped_or_unknown_item"})
    for item in items:
        item_id = item["id"]
        exact, unclear = [], []
        for source in sources:
            for prior_source in item.get("sources", []):
                if source_errors(prior_source):
                    continue
                match, ambiguous = compare_identity(source, prior_source)
                exact += match
                unclear += ambiguous
        if exact:
            record_overlap(result, item, sorted(set(exact)))
            continue
        reviews = [rel for rel in relations if rel.get("prior_item_id") == item_id]
        if len(reviews) > 1:
            result["holds"].append({"prior_item_id": item_id, "reason": "conflicting_or_duplicated_relationship_records"})
            continue
        if reviews:
            review = reviews[0]
            errors = relationship_errors(review)
            if errors:
                result["holds"].append({"prior_item_id": item_id, "reason": "comparison_evidence_invalid", "details": errors})
            elif review["relation"] == "same_announcement":
                record_overlap(result, item, ["reviewed_same_announcement"], review["evidence"])
            elif review["relation"] == "unclear":
                result["holds"].append({"prior_item_id": item_id, "reason": review["reason"]})
            elif unclear and review["relation"] != "distinct_followup":
                result["holds"].append({"prior_item_id": item_id, "reason": "identifier_ambiguity_requires_explicit_followup_review", "details": sorted(set(unclear))})
            else:
                result["reviewed_relationships"].append({"prior_item_id": item_id, "relation": review["relation"], "reason": review["reason"], "change_summary": review.get("change_summary"), "evidence": review["evidence"]})
        elif unclear:
            result["holds"].append({"prior_item_id": item_id, "reason": "identifier_ambiguity", "details": sorted(set(unclear))})
        elif item["reviewable"]:
            result["review_needed"].append(item_id)
        else:
            result["unread_prior_items"].append(item_id)
    summaries = {x["prior_item_id"] for x in result["prior_mentions"] if x["prior_use"] == "detailed_summary"}
    if result["prior_mentions"]:
        result["disclosure_required"] = True
        result["newness"] = "deepening_of_prior_summary" if summaries else "previously_listed"
    if summaries:
        disclosure = candidate.get("reuse_disclosure", {})
        errors = relationship_errors({**disclosure, "relation": "same_announcement", "reason": disclosure.get("added_value")})
        if disclosure.get("classification") != "deepening" or not summaries <= set(disclosure.get("prior_item_ids", [])) or errors:
            result["review_needed"].extend(sorted(summaries))
        else:
            result["reuse_disclosure"] = disclosure
    if result["matches"]:
        result["newness"] = "formally_published_same_original"
        result["status"] = "exclude_duplicate"
    elif result["holds"]:
        result["status"] = "hold"
    elif result["review_needed"]:
        result["status"] = "review_required"
    elif not coverage["complete"] and not any(item["reviewable"] for item in items):
        result["status"] = "unassessed_missing_coverage"
    else:
        result["status"] = "eligible_in_checked_scope"
    result["meaning"] = "Evidence bookkeeping and duplicate screening only. Does not certify source truth, reading thresholds, selection quality, or publication readiness."
    return result


def record_overlap(result: dict, item: dict, basis: list[str], evidence: list[dict] | None = None) -> None:
    record = {"prior_item_id": item["id"], "prior_use": item.get("prior_use"), "basis": basis}
    if evidence is not None:
        record["evidence"] = evidence
    if item.get("prior_use") == "formal":
        result["matches"].append(record)
    elif item.get("prior_use") in {"candidate_list", "detailed_summary"}:
        result["prior_mentions"].append(record)
    else:
        result["holds"].append({"prior_item_id": item["id"], "reason": "prior_use_unconfirmed"})


def evaluate(payload: dict, *, expected_mailbox: str | None = None) -> dict:
    if payload.get("schema_version") != "1.0":
        raise ValueError("schema_version must be 1.0")
    plan = date_plan(payload["issue_date"], payload.get("collection_dates"), payload.get("duplicate_date_range"))
    coverage, items = assess_snapshot(payload["snapshot"], plan["duplicate_dates"], payload.get("previous_snapshot_digest"), expected_mailbox)
    candidates = [assess_candidate(candidate, items, coverage) for candidate in payload.get("candidates", [])]
    return {"schema_version": "1.0", "plan": plan, "coverage": coverage,
            "collection_may_continue": True, "no_duplicates_claim_allowed": False,
            "current_primary_review_satisfied": coverage["primary_mail_review_complete"],
            "candidates": candidates,
            "candidate_counts": {status: sum(c["status"] == status for c in candidates) for status in
                ("exclude_duplicate", "hold", "review_required", "unassessed_missing_coverage", "eligible_in_checked_scope")},
            "note": "Use verified Gmail sent-mail MD/PDF evidence for the current primary review. Legacy PolicyWiki input is auxiliary only. Historical same-content HWPX is excluded; new HWPX QA and five-file delivery remain required. Report prior summaries as deepening, not new sources. Never claim unrestricted no duplication."}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="Evidence-led JSON input; see cloud_issue.schema.json")
    parser.add_argument("--output", type=Path, help="Write JSON result; otherwise stdout")
    parser.add_argument("--expected-mailbox", help="Expected Gmail profile from the installer's gmail.history_mailbox_email setting")
    args = parser.parse_args()
    try:
        result = evaluate(json.loads(args.input.read_text(encoding="utf-8")), expected_mailbox=args.expected_mailbox)
    except (KeyError, TypeError, ValueError) as exc:
        print(json.dumps({"error": str(exc), "collection_may_continue": True,
                          "meaning": "Repair the evidence input. This is not a finding of no duplication."}, ensure_ascii=False), file=sys.stderr)
        return 2
    text = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.write_text(text, encoding="utf-8")
    else:
        print(text, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
