# Owner review records

A reviewer supplies evidence to the owner. The owner verifies the original authorship, actual models and effort, independent execution, complete findings, raw tests and any applicable quest contract. Keep the originals privately. Record only short factual descriptions and SHA-256 digests. Never include private reports, personal details, credentials or session links. An owner attestation is the trust boundary. This program cannot prove which provider ran a model from a string.

The default-branch workflow handles GitHub `repository_dispatch` events with `event_type` set to `review-bound`. Only the repository owner's GitHub user ID is accepted. The event's `client_payload` is the record described below. No receipt posted in a PR body or comment is consumed. The job uses the default commit's Python file and model map, reads GitHub metadata and writes commit statuses. It never fetches files from the PR or executes commands from evidence. Ordinary CI, Gauntlet, maintainer review and independent approvals remain separate requirements.

## Before an audit

1. Confirm authority, actual model availability, effort and the applicable contract. Build a private JSON plan from GitHub's current refs. See the synthetic `packet("PREFLIGHT")` fixture in [the tests](../tests/test_review_bound.py) for field types. Never submit fixtures.
2. The owner must have an existing authorized receipt path. Once the workflow is on the default branch, an authorized owner can use GitHub's repository dispatch endpoint with that plan as the payload. Send one record at a time and wait for the run to finish. This probe writes only `review-bound/preflight`. It does not start an audit.
3. From the trusted default-branch checkout run `python3 -I tools/review_bound.py preflight PLAN.json`. The read-only check requires the exact plan digest, an active workflow and a successful first-attempt owner dispatch on the current default SHA in the last 24 hours. Missing API access, a stale binding or an unsupported model blocks the launch. A passing check cannot authorize work by itself.

An unmerged workflow cannot run this path. Keep integration blocked until an independently authorized bootstrap installs it. Never create retrospective probes or start another technical round to fill an evidence gap.

## Common fields

Use a JSON object with integer `schema` 1, `kind`, `author`, `binding` and the additional fields for exactly one record type. Extra fields are rejected. Use full lowercase Git object IDs and 64-character lowercase SHA-256 evidence digests.

- `binding` contains `repo` (owner/repository), `pr` (number), `author_id` (numeric GitHub PR author), `head`, `target` (branch name), `tip` (live target SHA), `merge_base` (GitHub comparison ancestor of tip and head) and `policy` (current main SHA). A stacked target's tip can differ from its comparison ancestor. Confirm both again before integration. Any movement invalidates the record, even when an older status remains visible.
- `author` records the original model and effort. A model record has exactly `model` and `effort`. Active identities are `claude-opus-5-5`, `gpt-6.3-astra`, `gemini-4-neon` and `gemini-4-neon-high`. Use `high` or the explicit OpenAI `xhigh`. Medium effort is ineligible, including the medium Neon identity. An older `gpt-6.2-astra` author can be preserved in correction history only. Never substitute a newer key or change a published quest's model contract.

## Records and outcomes

- **PREFLIGHT** includes `route` and two `reviewers` as model records. For `APPROVALS` they must cover both other families. For `GROUPED` on current Astra work they are Opus followed by supplementary Astra. The latter can never supply independent OpenAI approval for its own family.
- **APPROVALS** includes exactly two `reviews`. Each extends a model record with `verdict` equal to `APPROVE`, the current `head`, `merge_base` and a distinct `evidence` digest of the complete owner-verified review bound to this PR. Only this route can set `review-bound` to success. It cannot create a native GitHub review.
- **BUILDER_FIXED** records a demonstrated final correction after exactly three grouped rounds. Include `builder` as the actual current Astra model record, `self_review` with corrected `head` and `evidence`, `rounds` and `corrections`. The original author stays intact. The resulting status stays pending for independent approvals.
  - Each ordered round contains `round` (1 through 3), reviewed `head`, its `merge_base` against the live target, and the original `opus` and `astra` reports. Each report extends a high-effort model record with `verdict`, `evidence` and `findings` (stable IDs). Preserve Opus `CHANGES` or `NEEDS_EVIDENCE` and supplementary Astra `FINDINGS`, `CLEAR` or `UNVERIFIED` exactly. Only CLEAR has an empty finding list.
  - Supply one correction per distinct finding ID with `finding`, `change`, regression command `test`, `before` and `after`. The last two contain `head`, `result` and `evidence`. Demonstrate FAIL on the final reviewed SHA and PASS on the corrected descendant. Each digest must be distinct. Leave unavailable, disputed or partially demonstrated findings pending. Never invent a third round, a failed test or an approval.

Archive the exact owner record and run ID privately. The status description carries the digest of the record serialized by `fingerprint`. Recheck the head, comparison ancestor, target tip, policy and corresponding run before relying on any status. The GitHub status is attached to a commit and cannot follow later base movement.
