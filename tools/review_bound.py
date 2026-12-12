"""Validate original owner comments against GitHub. Never load a pull request's code."""
import argparse
import base64
import subprocess
import hashlib
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request
from datetime import datetime
from pathlib import Path

REPO = "thepianistdirector/vital-rehearsal"
WORKFLOW = ".github/workflows/review-bound.yml"
RUN_URL = f"https://github.com/{REPO}/actions/runs/"
CHECK = "review-bound"
ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ".github/grouped-reviews.json"
MARKER = "<!-- review-bound v1 -->"
MISSING = "Need two independent cross-family approvals"
OPUS, ASTRA, NEON = "claude-opus-5-5", "gpt-6.3-astra", "gemini-4-neon"
HISTORICAL = "gpt-6.2-astra"
FAMILIES = {OPUS: "anthropic", ASTRA: "openai", NEON: "google",
            NEON + "-high": "google", NEON + "-medium": "google"}


class Rejected(ValueError):
    """The record cannot establish the requested fact."""


def require(condition, reason):
    if not condition:
        raise Rejected(reason)


def fields(value, keys):
    require(type(value) is dict and set(value) == set(keys.split()), "Unexpected record fields")


def number(value):
    require(type(value) is int and value > 0, "Invalid identifier")
    return value


def hex_id(value, length=40):
    require(isinstance(value, str) and re.fullmatch(f"[a-f0-9]{{{length}}}", value)
            and value != "0" * length, "Invalid commit or evidence digest")
    return value


def fingerprint(data):
    wire = json.dumps(data, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return hashlib.sha256(wire.encode()).hexdigest()


def unique_fields(pairs):
    obj = dict(pairs)
    require(len(pairs) == len(obj), "Duplicate key")
    return obj


def read(path):
    return json.loads(Path(path).read_bytes(), object_pairs_hook=unique_fields)


def family(person, *, historic=False):
    name = person["model"]
    if historic and name == HISTORICAL:
        provider = "openai"
    else:
        require(name in (OPUS, ASTRA, NEON, NEON + "-high"), "Unsupported model")
        provider = FAMILIES[name]
    require(person["effort"] == "high" or (provider == "openai" and person["effort"] == "xhigh"),
            "Unsupported effort")
    return provider


def author_family(author):
    if author == {"model": "external", "effort": None}:
        return "external"
    return family(author)


def independent(author, reviewers):
    providers = [author_family(author)] + [family(r) for r in reviewers]
    require(len(set(providers)) == 3, "Two independent reviewer families required")


def model_record(person):
    fields(person, "model effort")


def validate_plan(packet):
    fields(packet, "schema kind binding author route reviewers")
    reviewers = packet["reviewers"]
    require(type(reviewers) is list and len(reviewers) == 2, "Two planned reviewers required")
    for reviewer in reviewers:
        model_record(reviewer)
        family(reviewer)
    require(packet["route"] == "APPROVALS", "Unknown review route")
    independent(packet["author"], reviewers)


def approvals(packet):
    fields(packet, "schema kind binding author reviews")
    reviews, binding = packet["reviews"], packet["binding"]
    require(type(reviews) is list and len(reviews) == 2, "Incomplete approvals")
    evidence = set()
    for review in reviews:
        fields(review, "model effort verdict head merge_base evidence")
        require(review["head"] == binding["head"] and review["merge_base"] == binding["merge_base"],
                "Stale approval")
        require(review["verdict"] == "APPROVE", "Missing approval")
        evidence.add(hex_id(review["evidence"], 64))
    require(len(evidence) == 2, "Duplicate evidence")
    independent(packet["author"], reviews)


def common(api, a, b):
    return api.get(f"/compare/{hex_id(a)}...{hex_id(b)}")["merge_base_commit"]["sha"]


def builder_fixed(api, packet):
    """Reconcile three technical rounds. This path never grants approval."""
    fields(packet, "schema kind binding author builder rounds corrections self_review")
    binding = packet["binding"]
    model_record(packet["builder"])
    require(packet["builder"]["model"] == ASTRA and family(packet["builder"]) == "openai"
            and packet["author"]["model"] in (ASTRA, HISTORICAL), "Unrecognized builder")
    history = packet["rounds"]
    require(type(history) is list and len(history) == 3, "Expected exactly three rounds")
    evidence, findings = set(), set()

    def proof(item):
        digest = hex_id(item["evidence"], 64)
        require(digest not in evidence, "Reused evidence")
        evidence.add(digest)

    previous = None
    for index, item in enumerate(history, 1):
        fields(item, "round head merge_base opus astra")
        require(number(item["round"]) == index, "Out-of-order round")
        head = hex_id(item["head"])
        require(common(api, binding["tip"], head) == item["merge_base"], "Wrong review base")
        if previous and previous != head:
            require(common(api, previous, head) == previous, "Unrelated reviewed commit")
        previous = head
        for key, name, verdicts in (
            ("opus", OPUS, ("NEEDS_EVIDENCE", "CHANGES", "APPROVE")),
            ("astra", ASTRA, ("CLEAR", "FINDINGS", "UNVERIFIED")),
        ):
            report = item[key]
            fields(report, "model effort verdict findings evidence")
            require(report["model"] == name and report["effort"] == "high"
                    and report["verdict"] in verdicts, "Invalid technical review")
            proof(report)
            ids = report["findings"]
            require(type(ids) is list and bool(ids) == (report["verdict"] not in ("CLEAR", "APPROVE")),
                    "Missing findings or contradictory verdict")
            for code in ids:
                require(isinstance(code, str) and re.fullmatch(r"[A-Za-z0-9_.-]{1,64}", code),
                        "Invalid finding identifier")
                findings.add(code)
            require(len(ids) == len(set(ids)), "Duplicate finding")
    final = binding["head"]
    require(previous != final and common(api, previous, final) == previous, "No descendant correction")
    review = packet["self_review"]
    fields(review, "head evidence")
    require(review["head"] == final, "Stale builder self-review")
    proof(review)
    changes = packet["corrections"]
    require(type(changes) is list and changes, "Missing corrections")
    for correction in changes:
        fields(correction, "finding change test before after")
        require(correction["finding"] in findings, "Unexpected or duplicated correction")
        findings.remove(correction["finding"])
        for key in ("change", "test"):
            text = correction[key]
            require(isinstance(text, str) and text.strip(), "Missing correction or regression")
        for key, head, result in (("before", previous, "FAIL"), ("after", final, "PASS")):
            test = correction[key]
            fields(test, "head result evidence")
            require(test["head"] == head and test["result"] == result, "Missing regression proof")
            proof(test)
    require(not findings, "Unresolved findings")


def live(api, pr, policy):
    current = api.get(f"/pulls/{number(pr)}")
    require(current["state"] == "open", "PR is closed")
    target = current["base"]["ref"]
    tip = hex_id(api.get("/branches/" + urllib.parse.quote(target, safe=""))["commit"]["sha"])
    head = hex_id(current["head"]["sha"])
    require(api.get("/branches/main")["commit"]["sha"] == hex_id(policy), "Consumer moved")
    return dict(repo=REPO, pr=pr, author_id=number(current["user"]["id"]), head=head, target=target,
                tip=tip, merge_base=hex_id(common(api, tip, head)), policy=policy)


def validate(packet, actual, models):
    require(all(k in packet for k in ("kind", "author", "binding")), "Missing record fields")
    require(models == FAMILIES, "Unexpected trusted provider map")
    require(type(packet.get("schema")) is int and packet["schema"] == 1, "Unknown schema")
    require(fingerprint(packet["binding"]) == fingerprint(actual), "Stale or foreign binding")
    model_record(packet["author"])
    if packet["kind"] == "BUILDER_FIXED":
        family(packet["author"], historic=True)
    else:
        author_family(packet["author"])


def owner_of(repo):
    require(repo["full_name"] == REPO and repo["default_branch"] == "main"
            and repo["owner"]["type"] == "User", "Wrong repository")
    return number(repo["owner"]["id"])


def validate_receipt(api, packet, models, actual):
    """Validate a normalized record. Only the comment reader can publish a status."""
    validate(packet, actual, models)
    if packet["kind"] == "PREFLIGHT":
        validate_plan(packet)
    elif packet["kind"] == "APPROVALS":
        approvals(packet)
    elif packet["kind"] == "BUILDER_FIXED":
        builder_fixed(api, packet)
    else:
        raise Rejected("Unknown record")
    return packet["kind"]


def pages(api, path):
    for page in range(1, 101):
        rows = api.get(f"{path}per_page=100&page={page}")
        require(type(rows) is list, "Invalid page")
        yield from rows
        if len(rows) < 100:
            return
    raise Rejected("Incomplete history")


def records(api, pr, owner):
    result, originals = {}, set()
    for comment in pages(api, f"/issues/{pr}/comments?"):
        user = comment["user"]
        if (user["id"] != owner["id"] or user["type"] != "User"
                or user["login"].casefold() != owner["login"].casefold()):
            continue
        if comment["created_at"] and comment["created_at"] == comment["updated_at"]:
            originals.add(number(comment["id"]))
        body = comment["body"].strip()
        if not body.startswith(MARKER):
            continue
        key = number(comment["id"])
        require(key > max(result, default=0) and comment["created_at"]
                and comment["created_at"] == comment["updated_at"], "Edited or unordered receipt")
        match = re.fullmatch(re.escape(MARKER) + r"\s*```json\s+(\{.*\})\s*```", body, re.S)
        require(match, "Malformed owner comment")
        result[key] = json.loads(match[1], object_pairs_hook=unique_fields)
    return result, originals


def declaration(pr, owner_id):
    body = pr.get("body") or ""
    names, efforts = [], []
    for line in body.splitlines():
        if re.match(r"\s*built-by(?:-effort)?\s*:", line, re.I):
            key, value = line.split(":", 1)
            require(key in ("Built-by", "Built-by-effort"), "Ambiguous declaration")
            (names if key == "Built-by" else efforts).append(value.strip())
    if not names and not efforts and number(pr["user"]["id"]) != owner_id:
        require(pr["user"]["type"] == "User", "Unsupported external author")
        author = dict(model="external", effort=None)
    else:
        require(len(names) == len(efforts) == 1, "Missing or ambiguous author")
        author = dict(model=names[0], effort=efforts[0])
        family(author)
    return author, hashlib.sha256(body.encode()).hexdigest()


BINDING_FIELDS = set("head_sha base_sha pr_body_sha256 author_model author_effort round "
                     "repo pull_number author_id target_ref target_sha policy_sha evidence_sha256".split())
VOTE_FIELDS = BINDING_FIELDS | {"reviewer_model", "effort", "verdict", "findings", "review_id"}
FINAL_FIELDS = BINDING_FIELDS | {"kind", "verdict", "mode", "quota_evidence_sha256"}


def bound(row, author, body, head, base):
    require(row.get("author_model") == author["model"]
            and row.get("author_effort") == author["effort"]
            and (author["effort"] is not None or "author_effort" not in row)
            and row.get("head_sha") == head and row.get("base_sha") == base
            and row.get("pr_body_sha256") == body and number(row.get("round")) <= 3,
            "Receipt binding mismatch")


def target_binding(row, binding):
    require(number(row.get("pull_number")) == binding["pr"] and row.get("repo") == REPO
            and row.get("target_sha") == binding["tip"]
            and number(row.get("author_id")) == binding["author_id"]
            and row.get("target_ref") == binding["target"]
            and row.get("policy_sha") == binding["policy"], "Stale target or author")


def verify_ci(api, row, binding, parent):
    head = binding["head"]
    require(isinstance(row["checks"], str) and row["checks"].strip()
            and row["reviewed_parent"] == parent, "Missing correction checks")
    commit = api.get("/commits/" + head)
    require(commit["sha"] == head and [p["sha"] for p in commit["parents"]] == [parent],
            "Correction must be a single child of the reviewed head")
    run_id = number(row["check_run_id"])
    path = f"/actions/runs/{run_id}"
    run = api.get(path)
    require(run["id"] == run_id and run["event"] == "pull_request"
            and run["path"] == ".github/workflows/ci.yml"
            and run["head_sha"] == head and run["repository"]["full_name"] == REPO
            and run["head_repository"]["full_name"] == REPO and run["status"] == "completed"
            and run["conclusion"] == "success" and any(
                p["number"] == binding["pr"] and p["head"]["sha"] == head for p in run["pull_requests"]),
            "Missing CI run on this PR and head")
    jobs = api.get(path + "/jobs?per_page=100")
    require(jobs["total_count"] == len(jobs["jobs"]) and any(
        j["name"] == "Linux x86_64 CPython 3.12 verification" and j["head_sha"] == head
        and j["status"] == "completed" and j["conclusion"] == "success" for j in jobs["jobs"]),
        "Missing successful verification job")


def resolve_pairs(rows, final_id, steps, author, body, archive=None):
    """Resolve original comments in order, including intervening withdrawals."""
    history, selected = [], []
    for step in steps:
        index = number(step["round"])
        item = dict(round=index, head=hex_id(step["head_sha"]), merge_base=hex_id(step["base_sha"]))
        for role, name in (("opus", OPUS), ("astra", ASTRA)):
            key = number(step["technical" if role == "opus" else "supplementary"])
            require(key < final_id and (not selected or key > selected[-1]), "Bad receipt order")
            selected.append(key)
            r = rows[key]
            require(r.keys() <= VOTE_FIELDS, "Unknown historical review field")
            for field in ("repo", "author_id", "pull_number", "target_ref"):
                if field in r:
                    require(r[field] == rows[final_id][field], "Conflicting historical attribution")
            bound(r, author, body, item["head"], item["merge_base"])
            require(r["round"] == index and r["reviewer_model"] == name and r["effort"] == "high",
                    "Wrong reviewer or round")
            proof = hex_id(r["review_id"], 64)
            if archive is not None:
                require(proof == archive["sources"][str(index)][role]
                        and r["evidence_sha256"] == rows[final_id]["evidence_sha256"],
                        "Unpinned source or evidence")
            item[role] = dict(model=name, effort=r["effort"], verdict=r["verdict"],
                              findings=r["findings"], evidence=proof)
        history.append(item)
    require([key for key in rows if selected[0] <= key < final_id] == selected,
            "Intervening objection or replacement")
    return history


def correction(api, rows, key, binding, author, body, models, archive=None):
    row = rows[key]
    require(row.keys() <= FINAL_FIELDS | {"rounds", "fixes", "builder", "self_review",
                                         "checks", "check_run_id", "reviewed_parent"},
            "Unknown correction field")
    require(row["round"] == 3 and author["model"] == ASTRA
            and type(row["rounds"]) is list and len(row["rounds"]) == 3, "Invalid correction")
    hex_id(row["evidence_sha256"], 64)
    rounds = resolve_pairs(rows, key, row["rounds"], author, body, archive)
    require(all(r["astra"]["verdict"] != "UNVERIFIED" for r in rounds),
            "Unverified supplementary evidence")
    fixes = []
    for fix in row["fixes"]:
        require(all(isinstance(fix[k], str) and fix[k].strip()
                    for k in ("finding", "correction", "test", "before", "after"))
                and fix["before"].strip() != fix["after"].strip(), "Incomplete observations")
        proof = fix["regression"]
        require((proof["finding"], proof["change"], proof["test"])
                == (fix["id"], fix["correction"], fix["test"]), "Wrong regression")
        fixes.append(proof)
    packet = dict(kind="BUILDER_FIXED", schema=1, binding=binding, author=author,
                  builder=row["builder"], self_review=row["self_review"], rounds=rounds, corrections=fixes)
    validate_receipt(api, packet, models, binding)
    return rounds[-1]


def historical(api, rows, key, binding, author, body, owner, models, archive):
    final = rows[key]
    pr = binding["pr"]
    require(pr != 32 and binding["author_id"] == owner and author["model"] == ASTRA
            and archive["repository"] == REPO and final["mode"] == "neon-quota-outage"
            and "reviewer_model" not in final and key == max(rows), "Not an archived candidate")
    pin = archive["pulls"][str(pr)]
    allowed = {key}
    if final.get("kind") == "grouped_review":
        allowed.update((final.get("technical"), final.get("supplementary")))
    require(all(k in allowed or r.get("head_sha") != binding["head"] for k, r in rows.items()),
            "Additional candidate objection or replacement")
    require(hex_id(final["quota_evidence_sha256"], 64) == archive["quotaEvidence"]
            and hex_id(final["evidence_sha256"], 64) == pin["digest"] != archive["quotaEvidence"]
            and pin["candidate"] == binding["head"] and pin["round"] == final["round"],
            "Unpinned candidate")
    fixed = final["kind"] == "builder_correction" and final["verdict"] == "BUILDER_FIXED"
    if fixed:
        pair = correction(api, rows, key, binding, author, body, models, archive)
        verify_ci(api, final, binding, pair["head"])
    else:
        require(final.keys() <= FINAL_FIELDS | {"technical", "supplementary"}, "Unknown group field")
        require(final["kind"] == "grouped_review" and final["verdict"] == "RECORDED",
                "Invalid direct record")
        pair, = resolve_pairs(rows, key, [final], author, body, archive)
        require(pair["astra"]["verdict"] == "CLEAR" and pair["astra"]["findings"] == []
                and pair["opus"]["evidence"] != pair["astra"]["evidence"], "Not a clear audit")
    require(pair["head"] == pin["reviewed"] and pair["merge_base"] == pin["base"]
            and pair["opus"]["verdict"] == pin["opus"] == "APPROVE"
            and pair["opus"]["findings"] == [] and pair["astra"]["verdict"] == pin["astra"],
            "No pinned final approval")
    return "Verified historical correction" if fixed else "Verified historical pair"


def decision(api, rows, binding, author, body, owner, models, archive):
    votes = {}
    for key, row in rows.items():
        if hex_id(row["head_sha"]) != binding["head"]:
            continue
        if row.get("verdict") == "BUILDER_FIXED" or row.get("kind") == "grouped_review":
            bound(row, author, body, binding["head"], binding["merge_base"])
            target_binding(row, binding)
            if "mode" in row or row.get("kind") == "grouped_review":
                return historical(api, rows, key, binding, author, body, owner, models, archive)
            correction(api, rows, key, binding, author, body, models)
            continue
        name = row.get("reviewer_model")
        if name not in FAMILIES:
            votes.clear()
            continue
        provider = FAMILIES[name]
        # Even weak or incomplete objections withdraw that family's previous vote.
        votes.pop(provider, None)
        if provider == author_family(author) or row.get("verdict") != "APPROVE":
            continue
        try:
            bound(row, author, body, binding["head"], binding["merge_base"])
            target_binding(row, binding)
            vote = dict(model=name, effort=row["effort"], verdict=row["verdict"],
                        head=row["head_sha"], merge_base=row["base_sha"],
                        evidence=hex_id(row["evidence_sha256"], 64))
            family(vote)
            require(row.keys() <= VOTE_FIELDS and row.get("findings", []) == [],
                    "Unresolved or ambiguous vote")
        except (Rejected, KeyError):
            continue
        votes[provider] = vote
    if len(votes) < 2:
        return None
    packet = dict(schema=1, kind="APPROVALS", author=author, binding=binding,
                  reviews=list(votes.values())[-2:])
    validate_receipt(api, packet, models, binding)
    return "Independent current approvals"


def open_heads(api, head):
    return [pr["number"] for pr in pages(api, "/pulls?state=open&") if pr["head"]["sha"] == head]


def snapshot(api, pr, owner, policy):
    require(pr["base"]["repo"]["full_name"] == REPO, "Unexpected base repository")
    binding = live(api, pr["number"], policy)
    require(binding["head"] == pr["head"]["sha"] and binding["target"] == pr["base"]["ref"]
            and binding["author_id"] == pr["user"]["id"], "PR moved")
    author, body = declaration(pr, owner)
    return binding, author, body


def withdrawal(event, owner):
    """Remember withdrawn owner evidence even when it vanishes from the comments API."""
    comment = event.get("comment", {})
    if event.get("action") not in ("edited", "deleted") or comment.get("user", {}).get("id") != owner:
        return None
    old = event.get("changes", {}).get("body", {}).get("from") or ""
    if any(value.strip().startswith(MARKER) for value in (old, comment.get("body") or "")):
        return number(comment["id"])
    return None


def after_withdrawals(api, n, head, rows):
    # Previous statuses can only disqualify evidence, never grant a vote.
    cutoff = 0
    for status in pages(api, f"/commits/{head}/statuses?"):
        if (status["context"] == CHECK and status["state"] == "failure"
                and status["creator"]["login"] == "github-actions[bot]"):
            match = re.fullmatch(f"Withdrawn PR {n} record ([0-9]+)", status.get("description") or "")
            if match:
                cutoff = max(cutoff, int(match[1]))
    return {k: row for k, row in rows.items() if k > cutoff}


def resolve(api, event_name, event):
    """The queue uses a live PR number, even when a fork run has no PR array."""
    owner_of(event["repository"])
    if event_name == "issue_comment" and event["issue"].get("pull_request") is not None:
        return number(event["issue"]["number"])
    if event_name == "workflow_run" and event["workflow_run"]["event"] == "pull_request":
        matches = open_heads(api, hex_id(event["workflow_run"]["head_sha"]))
        # A shared head is rejected by the verifier under the same deterministic key.
        if matches:
            return min(map(number, matches))
    return None


def run_history(api):
    """Walk an unfiltered, consecutive prefix of this workflow's newest runs."""
    previous = None
    for page in range(1, 101):
        data = api.get(f"/actions/workflows/review-bound.yml/runs?per_page=100&page={page}")
        runs = data["workflow_runs"]
        require(type(runs) is list, "Unreadable run history")
        for run in runs:
            sequence = number(run["run_number"])
            require(previous is None or sequence == previous - 1, "Gap in run history")
            previous = sequence
            require(run["path"] == WORKFLOW, "Unexpected workflow")
            yield run
        if len(runs) < 100:
            return
    raise Rejected("Run history limit exceeded")


def continuous_records(api, n, run_id, rows, originals):
    """Run metadata can invalidate live records but can never supply an approval.

    Require coverage back to the originals, or a newer withdrawal boundary.
    An absent owner comment counts as withdrawn even if no deletion job ran.
    """
    seen = set()
    anchored = False
    for run in run_history(api):
        anchored |= number(run["id"]) == run_id
        title = run["display_title"]
        if run["event"] == "issue_comment":
            match = re.fullmatch(r"RB2/([1-9][0-9]*)/(created|edited|deleted)/([0-9]+)", title)
            require(match, "Missing comment event metadata")
            pr, action, key = match.groups()
            key = int(key)
            if int(pr) == n and key:
                if action != "created" or key not in originals:
                    # Everything before this edit, deletion or missing original is stale.
                    # Never drop a newer objection that is still awaiting indexing.
                    require(anchored, "Newer withdrawal")
                    if not seen:
                        return {}
                    start = min(seen)
                    require(start > key, "Conflicting delivery order")
                    suffix = {k: row for k, row in rows.items() if k >= start}
                    require(suffix.keys() <= seen, "Unconfirmed comment sequence")
                    return suffix
                if key in rows:
                    seen.add(key)
        else:
            require(run["event"] == "workflow_run" and title == "RB2/0/completed/0",
                    "Unexpected workflow event")
        if anchored and seen == rows.keys():
            return rows
    raise Rejected("Missing workflow history for current evidence")


def usable_records(api, n, owner, head, run_id):
    rows, originals = records(api, n, owner)
    rows = after_withdrawals(api, n, head, rows)
    return continuous_records(api, n, run_id, rows, originals)


def verify(api, event_name, event, models, archive, policy, run_id, queued=None):
    owner = event["repository"]["owner"]
    owner_id = owner_of(event["repository"])
    n = resolve(api, event_name, event)
    if n is None or (queued is not None and n != queued):
        return
    trigger = event["workflow_run"]["head_sha"] if event_name == "workflow_run" else None
    pr = api.get(f"/pulls/{n}")
    head = hex_id(pr["head"]["sha"])
    if pr["state"] != "open" or pr["merged"] or (trigger and trigger != head):
        return
    state, message = "failure", "Invalid or unavailable owner evidence"
    try:
        require(pr["number"] == n and models == FAMILIES, "Unexpected policy")
        binding, author, body = snapshot(api, pr, owner_id, policy)
        usable = usable_records(api, n, owner, head, run_id)
        result = decision(api, usable, binding, author, body, owner_id, models, archive)
        require(open_heads(api, head) == [n] and live(api, n, policy) == binding
                and usable_records(api, n, owner, head, run_id) == usable,
                "Ambiguous or moving evidence")
        message = (result or MISSING) + " " + fingerprint([binding, body])
        if result:
            state = "success"
    except (ValueError, KeyError, TypeError, AttributeError, OSError, RecursionError):
        pass
    current = api.get(f"/pulls/{n}")
    if current["state"] != "open" or current["merged"] or current["head"]["sha"] != head:
        return
    if (current["body"] != pr["body"] or current["base"]["ref"] != pr["base"]["ref"]
            or current["user"]["id"] != pr["user"]["id"]):
        state, message = "failure", "PR changed during verification"
    removed = withdrawal(event, owner_id)
    if removed:
        state, message = "failure", f"Withdrawn PR {n} record {removed}"
    api.post("/statuses/" + head, dict(context=CHECK, state=state, description=message,
                                      target_url=RUN_URL + str(number(run_id))))
    return state


def preflight(api, packet, models):
    """Read only. Verify the deployed files, receipt path and actual status producer."""
    require(packet["kind"] == "PREFLIGHT" and packet["route"] == "APPROVALS",
            "Only independent reviewer plans are eligible")
    repo = api.get("")
    owner = owner_of(repo)
    policy = hex_id(packet["binding"]["policy"])
    n = number(packet["binding"]["pr"])
    pr = api.get(f"/pulls/{n}")
    binding, author, body = snapshot(api, pr, owner, policy)
    require(pr["number"] == n and not pr["locked"] and not pr["merged"]
            and packet["author"] == author, "Cannot submit records for this author or PR")
    validate_receipt(api, packet, models, binding)
    require(api.viewer() == owner and repo["permissions"]["push"]
            and isinstance(api.get(f"/issues/{n}/comments?per_page=1"), list), "Owner path unavailable")
    workflow = api.get("/actions/workflows/review-bound.yml")
    require(workflow["state"] == "active" and workflow["path"] == WORKFLOW, "Consumer unavailable")
    for path in (WORKFLOW, ".github/workflows/review-metadata.yml", ".github/review-models.json",
                 ARCHIVE, "tools/review_bound.py"):
        remote = api.get(f"/contents/{path}?ref={policy}")
        require(base64.b64decode(remote["content"]) == (ROOT / path).read_bytes(), "Deployment mismatch")
    statuses = api.get("/commits/" + binding["head"] + "/statuses?per_page=100")
    proof = next((s for s in statuses if s["context"] == CHECK), None)
    require(proof and proof["creator"]["login"] == "github-actions[bot]"
            and proof["description"].endswith(" " + fingerprint([binding, body]))
            and (proof["state"] == "success" or (proof["state"] == "failure"
                 and proof["description"].startswith(MISSING + " "))), "Missing current receipt")
    age = time.time() - datetime.fromisoformat(proof["created_at"].replace("Z", "+00:00")).timestamp()
    require(0 <= age <= 86400, "Expired receipt")
    match = re.fullmatch(re.escape(RUN_URL) + r"([1-9][0-9]*)", proof["target_url"])
    require(match, "Invalid run link")
    run = api.get("/actions/runs/" + match[1])
    require(run["event"] in ("issue_comment", "workflow_run") and run["path"] == WORKFLOW
            and run["workflow_id"] == workflow["id"] and run["status"] == "completed"
            and run["head_sha"] == policy and run["conclusion"] == proof["state"]
            and run["run_attempt"] == 1, "Untrusted consumer run")
    latest = api.get(f"/pulls/{n}")
    require(not latest["merged"] and not latest["locked"]
            and snapshot(api, latest, owner, policy) == (binding, author, body), "PR moved")


class ReadOnly:
    @staticmethod
    def request(path):
        result = subprocess.run(["gh", "api", "--method", "GET", path], check=True, timeout=15,
                                stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        return json.loads(result.stdout, object_pairs_hook=unique_fields)

    def viewer(self):
        return self.request("user")["id"]

    def get(self, path):
        return self.request("repos/" + REPO + path)


class GitHub:
    def __init__(self, token=None):
        self.token = token

    def get(self, path, body=None):
        headers = {"Accept": "application/vnd.github+json", "Content-Type": "application/json",
                   "X-GitHub-Api-Version": "2022-11-28"}
        if self.token:
            headers["Authorization"] = "Bearer " + self.token
        req = urllib.request.Request("https://api.github.com/repos/" + REPO + path,
                                     data=body, headers=headers)
        with urllib.request.urlopen(req, timeout=15) as response:
            return json.load(response)

    def post(self, path, data):
        require(self.token and re.fullmatch(r"/statuses/[a-f0-9]{40}", path), "No status transport")
        self.get(path, json.dumps(data).encode())


def main():
    parser = argparse.ArgumentParser()
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("consume")
    commands.add_parser("resolve")
    commands.add_parser("preflight").add_argument("plan")
    args = parser.parse_args()
    registry = read(ROOT / ".github/review-models.json")
    fields(registry, "schemaVersion models")
    require(type(registry["schemaVersion"]) is int and registry["schemaVersion"] == 1, "Invalid policy")
    if args.command in ("resolve", "consume"):
        name = os.environ["GITHUB_EVENT_NAME"]
        require(name in ("issue_comment", "workflow_run")
                and os.environ["GITHUB_REF"] == "refs/heads/main"
                and os.environ["GITHUB_REPOSITORY"] == REPO
                and os.environ["GITHUB_RUN_ATTEMPT"] == "1", "Wrong workflow context")
        api = GitHub(os.environ["GH_TOKEN"])
        event = read(os.environ["GITHUB_EVENT_PATH"])
        if args.command == "resolve":
            n = resolve(api, name, event)
            if n is not None:
                with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as output:
                    print(f"pr={n}", file=output)
            return
        result = verify(api, name, event, registry["models"], read(ROOT / ARCHIVE),
                        os.environ["GITHUB_SHA"], int(os.environ["GITHUB_RUN_ID"]),
                        number(int(os.environ["RESOLVED_PR"])))
        if result == "failure":
            sys.exit("Review evidence is missing or invalid.")
    else:
        preflight(ReadOnly(), read(args.plan), registry["models"])
        print("Preflight verified for this plan only.")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, TypeError, KeyError, OSError, AttributeError, RecursionError, subprocess.SubprocessError):
        sys.exit("Review evidence unavailable or invalid. Stop before starting any audit.")
