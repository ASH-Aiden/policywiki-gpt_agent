# KIAT cloud issue and duplication support

## Purpose and limits

This stdlib-only helper runs in the existing cloud execution workspace. It does not require the user's PC, a local Codex installation, a new account, a proxy, DNS changes, or a website deployment. It performs no network or mail operations. The collector obtains actual evidence through the supported web tool, the authenticated Gmail connector, or an authorized cloud browser; the helper consumes the resulting evidence records.

`cloud_issue.py` is evidence bookkeeping, not a fact verifier or an automatic topic selector. It validates evidence fields and identifiers, reports missing coverage, and applies explicitly documented comparisons. It cannot determine whether a quoted statement is true or whether the operator actually read the claimed pages. Never manufacture evidence records to satisfy this contract.

The original user instructions remain controlling: a three-day supplementary search, Monday collection over Friday–Sunday, original-source reading requirements, source length thresholds, and manuscript lengths. This helper neither relaxes nor changes those rules. In particular it does not adopt the old packaged skill's seven-day supplementary window.

## Files and execution

- `cloud_issue.py`: date planning, snapshot completeness, source identifiers, and evidence-led candidate comparisons.
- `cloud_issue.schema.json`: machine-readable JSON Schema 2020-12 input contract. The helper itself uses stdlib checks; it does not require a JSON Schema dependency.
- `test_cloud_issue.py` and `fixtures/synthetic_complete.json`: synthetic test data, visibly marked and never eligible for actual publication.
- Actual observations belong in the run-specific evidence register, not in the reusable skill.

```sh
python3 -m unittest discover -s scripts -p test_cloud_issue.py -v
```

Do not overwrite the evidence from a failed access attempt. Append a new observation or retain the earlier record with its route and timestamp. The browser observation supersedes the earlier incomplete web-only assessment for this collection window.

## Dates, scope, and completeness

Keep execution date `D` fixed when resuming. Convert an execution timestamp to Asia/Seoul with `issue_date_at`. Regular Monday collection is the preceding Friday, Saturday, and Sunday; Tuesday–Friday collection is the preceding day. An explicit manual collection range is recorded separately.

The duplicate window is the four calendar dates `D-3`, `D-2`, `D-1`, and the already-public portion of `D`. It never reaches farther back to fill three issues. A Sunday without a Claude issue is still that calendar day, not a reason to substitute Thursday.

Read the full Claude index and every in-scope issue's brief and both watches, including the source references. Confirm the author in issue details when the index is ambiguous. GPT-authored issues and the weekly domestic series are excluded. Keep all three items independently addressable; an original can duplicate across a brief/watch boundary.

Per-day status meanings:

| Status | Meaning |
| --- | --- |
| `public_none` | A complete accessible index was observed and no public Claude row for that date appeared. This is an observation at a recorded time. |
| `accessible` | The date has identified public Claude issue records. Detail/body completeness is checked separately. |
| `partial` | Some list/detail/body/reference coverage is missing. |
| `inaccessible` | The authorized route failed to provide the needed evidence. It is not evidence of no publication. |

The output logs all four dates, the actual issue/item counts, the one-brief/two-watch coverage of each issue, missing evidence, excluded issues, observation time, and a snapshot SHA-256 digest. `content_updated_at` stays null when the publisher does not expose an update time. `snapshot_changed_since_previous` compares serialized snapshot records, including observation timestamps; it is not a claim that the website's article content changed.

Missing website coverage never changes `collection_may_continue` to false. Continue collecting and reading sources; disclose the unconfirmed scope. The original user rule allows eligible candidates to proceed within the checked scope after the specified retry. Only an uncertain candidate or comparison is held; the helper does not stop the whole issue.

## Source identity and actual comparisons

Every primary source needs its official URL, the role `primary`, an identity scope, and an evidence record with URL, exact paragraph/page/section locator, observed statement, timestamp, method, and evidence basis. Prior-publication sources may be identified from the publication's reference list; a new candidate requires evidence from the actual primary source. This does not certify that the source meets the reading/length threshold: keep that in the source-reading note.

Canonicalization lowercases the URL scheme/host, removes fragments and known tracking parameters, and retains document-bearing query keys such as `indexId`. Path case, query values, repeated-key order, and version distinctions are preserved. It does not guess redirected URLs. DOI comparison is case-insensitive. A document ID must include its issuing namespace; the same number from two agencies is not the same document. IDs and DOIs must be actually observed, not reconstructed from a title.

An identical DOI, confirmed document ID/version, or confirmed document-specific canonical URL excludes the candidate as reuse of the same original, regardless of brief/watch type. Version differences and conflicting identifiers at one URL require review. A shared homepage or listing URL is not proof that two documents are identical.

Different source URLs do not establish distinct subjects. For each fully reviewed in-scope item, record one of:

- `same_announcement`: both sides' source evidence supports the same announcement or policy restatement; exclude it.
- `distinct_followup`: both sides' evidence identifies a changed legal effect, scope, funding, implementation date, technical method, new data, or new result; state the actual change and why it warrants separate treatment.
- `unrelated`: an explicit, evidenced comparison finds different announcements/subjects.
- `unclear`: explain the missing evidence and hold this candidate.

The first three require a reviewer, review time, reason, and evidence from both candidate and prior item. `distinct_followup` also requires `change_summary` and `changed_dimensions`. Merely selecting a label cannot substitute for source reading. No title similarity, word-overlap score, or unsupported semantic classifier is used.

Candidate statuses are `exclude_duplicate`, `hold`, `review_required`, `unassessed_missing_coverage`, or `eligible_in_checked_scope`. The last means only that the recorded, reviewed comparisons pass within the checked scope. It is not a writing approval or confirmation of primary-source facts. Output never licenses an unqualified “no duplicates” claim.

## Publication feed

No JSON/RSS endpoint is assumed or created. The schema is an evidence contract for records actually read through supported tools. A future publisher-maintained feed is optional; until verified, use the existing PolicyWiki index and detail pages.
