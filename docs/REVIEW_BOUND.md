# Owner review records

This repository adapts the [Build Commons contract at 83ac4e3](https://github.com/thepianistdirector/build-commons/blob/83ac4e327a241276479d77bacda5b25272d54f85/.github/review-bound.md) in Python. All executable code and policy come from the trusted default commit. The candidate cannot install its own reader. No live run is implied by this draft.

## Before spending a review round

Use the deployed default branch and an existing authorized owner session. Confirm actual model availability, independence, effort, scope and the applicable quest contract. Run the read-only check before requesting any review.

```sh
python3 -I tools/review_bound.py preflight PLAN.json
```

Create the private plan with these exact JSON fields. The synthetic [test fixture](../tests/test_review_bound.py) illustrates the types. Never submit test evidence.

- Use integer `schema` 1, `kind` PREFLIGHT and `route` APPROVALS.
- Set `binding` to an object containing `repo` (owner/repository), `pr` (number), `author_id` (numeric GitHub PR author), `head`, `target` (branch name), `tip` (live target SHA), `merge_base` (comparison ancestor of tip and head) and `policy` (current main SHA). Use full lowercase Git object IDs.
- Set `author` to the actual model record and `reviewers` to two model records from separate families outside the author's family. Each record contains only `model` and `effort`. For an external contributor use model `external` with JSON null effort.

The check uses only GitHub CLI GET requests. It compares the deployed reader, registry, archive and workflows byte for byte. It checks owner access, an unlocked PR and a matching GitHub Actions status less than 24 hours old from a completed first-attempt default-branch run. An explicit missing-approvals failure is normal before review. Stop for missing evidence, a startup failure, a stale record or any other failed preflight. Repeat after a description, target, policy or head change. A successful preflight grants no spending or review authority.

## Trusted reader

An `issue_comment` on an open PR wakes the reader. Completion of PR CI or the permissionless metadata notification can also wake it. Neither event supplies a vote. The job checks out only the trusted Python reader and JSON files at the immutable default SHA, reads live GitHub metadata and writes a single definitive `review-bound` commit status. No candidate checkout, run artifact, PR command, owner dispatch or manual pass participates. Ordinary CI, Gauntlet, maintainer review and repository protections remain independent.

The owner verifies the original evidence, actual model identities, corrections and test results privately. Retain the originals and full digests. Never post private reports, session links or credentials. Hashes identify evidence and cannot establish authorship by themselves.

## Author and ordinary approval

The PR description must have exactly one `Built-by: MODEL` and one `Built-by-effort: EFFORT` line. Require the exact active identities in [the registry](../.github/review-models.json). Only `high` qualifies, with `xhigh` also supported for `gpt-6.3-astra`. The literal medium Neon ID is ineligible. Preserve `gpt-6.2-astra` in old evidence only. A generic label, alias or missing owner declaration blocks approval. Only a non-owner human GitHub author with neither declaration can use the external path.

Each original owner comment begins with `<!-- review-bound v1 -->` followed by exactly one fenced JSON object with language `json`. The reader compares the numeric owner ID and login, requires distinct unedited records and rechecks the PR, target, policy and evidence. Preserve objections and record withdrawals as new comments. Edited records block verification. An edit or deletion of an owner comment invalidates earlier votes for that PR, even after the head moves or the PR reopens. Verify the live binding again before integration because a status cannot follow later base movement.

- Bind current votes and final attestations with `repo`, `pull_number`, `author_id`, `target_ref`, `target_sha` (live tip), `policy_sha`, `head_sha`, `base_sha` (merge base), `pr_body_sha256`, `author_model`, `author_effort` and integer `round` from 1 to 3. For external authors omit `author_effort`. Hash the **exact UTF-8 body including whitespace**. This is stricter than the reference's trimmed digest.
- An ordinary vote adds `reviewer_model`, `effort`, `verdict` APPROVE and a distinct full lowercase `evidence_sha256`. Any present `findings` must be empty. A later objection revokes that family's vote even with low or missing effort. Two independent approvals on the current binding are required. Supplementary observations never count as approvals.

## Withdrawal checks

The read-only resolver uses the open PR number for both comments and CI completions, including forks whose event contains no PR numbers. Only the verification job enters the per-PR queue. It resolves the number again before checking evidence. An ambiguous head cannot pass.

GitHub assigns each workflow run a number and a title before its jobs start. The title records the PR number, event action and owner comment ID, using zero for absent IDs. It contains no comment text. The reader walks consecutive run numbers back to the original records, including cancelled, failed and skipped runs. It checks the history again before reporting. Run metadata can disqualify evidence but cannot supply a vote. Existing withdrawal statuses remain effective.

A missing original owner comment, edit or deletion cuts off earlier votes. This applies conservatively to ordinary owner comments because their previous content may be unavailable. Only fresh, independently verified records after that boundary can qualify. A gap, unreadable history or missing run for a required receipt blocks approval. Do not reuse a green status when a later verification did not finish. GitHub cannot reflect an event that never reached it, and the reader cannot change a status while Actions is unavailable. Reconcile incomplete history with the owner before relying on any result.

## Three-round correction and historical exception

[The separate archive](../.github/grouped-reviews.json) holds the supplied historical source and quota digests. Its empty `pulls` map authorizes **zero** exceptions. The policy PR is excluded even if pinned. No new historical eligibility can be inferred from a description, missing review, quota report or comment.

For an eligible owner-authored Astra revision the original technical and supplementary records must appear in chronological order. Each carries its actual round, reviewed head, computed base, exact body digest, author model and effort, reviewer model, high effort, verdict, unique full source digest `review_id` and complete `findings` IDs. For archived pairs include the pinned PR `evidence_sha256` on both records. Interleaved withdrawals, replacements and later objections block the exception.

- A direct historical record requires a pinned unchanged candidate, Opus APPROVE and Astra CLEAR with empty findings. The last owner record carries the current binding, `kind` grouped_review, `verdict` RECORDED, original numeric comment IDs `technical` and `supplementary`, `mode` neon-quota-outage and the pinned `evidence_sha256` and `quota_evidence_sha256`. Omit `reviewer_model`.
- A correction uses `kind` builder_correction and `verdict` BUILDER_FIXED. Resolve all six records via three ordered `rounds` entries containing `round`, `head_sha`, `base_sha`, `technical` and `supplementary`. Retain Opus CHANGES, NEEDS_EVIDENCE or APPROVE and Astra FINDINGS or CLEAR exactly. UNVERIFIED cannot establish a correction. Include the actual Astra `builder` model record and `self_review` with corrected `head` and distinct `evidence` digest.
- Supply one `fixes` entry per finding with `id`, `finding`, `correction`, `test` and distinct observed `before` and `after` text. Each `regression` retains this repository's stronger proof with the same ID as `finding`, correction as `change`, identical `test`, and `before` and `after` objects containing `head`, `result` and distinct full `evidence` digests. Require FAIL on the reviewed parent and PASS on the corrected descendant.
- Outside the archive, omit the outage mode and quota digest. A correction alone cannot approve. An archived correction additionally needs the pinned final Opus approval and supplemental outcome, `reviewed_parent` as the single parent, `checks` and `check_run_id` (Actions run ID). The reader verifies this repository's CI path, PR, exact corrected SHA and completed successful verification job. A skipped job is insufficient.

See [offline examples and rejection cases](../tests/test_review_comments.py). Leave missing, disputed or unresolved items pending. Never invent a receipt or request another round to fill a gap.
