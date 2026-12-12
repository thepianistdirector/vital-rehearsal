"""Validate an owner dispatch against GitHub. Never load a pull request's code."""
import argparse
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
PROBE = CHECK + "/preflight"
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


def independent(author, reviewers):
    providers = [family(author)] + [family(r) for r in reviewers]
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
    if packet["route"] == "GROUPED":
        require([r["model"] for r in reviewers] == [OPUS, ASTRA]
                and packet["author"]["model"] == ASTRA, "Unsupported grouped plan")
    else:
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
            ("opus", OPUS, ("NEEDS_EVIDENCE", "CHANGES")),
            ("astra", ASTRA, ("CLEAR", "FINDINGS", "UNVERIFIED")),
        ):
            report = item[key]
            fields(report, "model effort verdict findings evidence")
            require(report["model"] == name and report["effort"] == "high"
                    and report["verdict"] in verdicts, "Invalid technical review")
            proof(report)
            ids = report["findings"]
            require(type(ids) is list and bool(ids) == (report["verdict"] != "CLEAR"),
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
    family(packet["author"], historic=packet["kind"] == "BUILDER_FIXED")


def owner_of(repo):
    require(repo["full_name"] == REPO and repo["default_branch"] == "main"
            and repo["owner"]["type"] == "User", "Wrong repository")
    return number(repo["owner"]["id"])


def consume(api, event, models, policy, run_id):
    require(event["action"] == CHECK and number(event["sender"]["id"]) == owner_of(event["repository"])
            and event["sender"]["type"] == "User", "Owner dispatch required")
    packet = event["client_payload"]
    require(type(packet) is dict and type(packet.get("binding")) is dict, "Missing record")
    pr = number(packet["binding"].get("pr"))
    actual = live(api, pr, policy)

    def status(context, state, description):
        api.post("/statuses/" + actual["head"], dict(
            context=context, state=state, description=description, target_url=RUN_URL + str(number(run_id))))

    probe = packet.get("kind") == "PREFLIGHT"
    if not probe:
        status(CHECK, "pending", "Checking current owner evidence")
    validate(packet, actual, models)
    digest = fingerprint(packet)
    if probe:
        validate_plan(packet)
        result = PROBE, "success", digest
    elif packet["kind"] == "APPROVALS":
        approvals(packet)
        result = CHECK, "success", "Independent approvals " + digest
    elif packet["kind"] == "BUILDER_FIXED":
        builder_fixed(api, packet)
        result = CHECK, "pending", "BUILDER_FIXED, independent approvals pending " + digest
    else:
        raise Rejected("Unknown record")
    require(live(api, pr, policy) == actual, "PR changed during verification")
    status(*result)


def preflight(api, packet, models):
    """Read only. Require a recent, successful owner probe on this exact plan."""
    require(packet["kind"] == "PREFLIGHT", "Expected preflight plan")
    owner = owner_of(api.get(""))
    policy = packet["binding"]["policy"]
    binding = live(api, packet["binding"]["pr"], policy)
    validate(packet, binding, models)
    validate_plan(packet)
    workflow = api.get("/actions/workflows/review-bound.yml")
    require(workflow["state"] == "active" and workflow["path"] == WORKFLOW, "Consumer unavailable")
    statuses = api.get("/commits/" + binding["head"] + "/status")["statuses"]
    proof = next((s for s in statuses if s["context"] == PROBE), None)
    require(proof and proof["state"] == "success" and proof["description"] == fingerprint(packet)
            and proof["creator"]["login"] == "github-actions[bot]", "Missing matching receipt")
    age = time.time() - datetime.fromisoformat(proof["created_at"].replace("Z", "+00:00")).timestamp()
    require(0 <= age <= 86400, "Expired receipt")
    match = re.fullmatch(re.escape(RUN_URL) + r"([1-9][0-9]*)", proof["target_url"])
    require(match, "Invalid run link")
    run = api.get("/actions/runs/" + match[1])
    require(run["event"] == "repository_dispatch" and run["path"] == WORKFLOW
            and run["head_sha"] == policy and run["conclusion"] == "success"
            and run["run_attempt"] == 1 and run["actor"]["id"] == owner, "Untrusted preflight run")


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
    commands.add_parser("preflight").add_argument("plan")
    args = parser.parse_args()
    policy = read(Path(__file__).resolve().parents[1] / ".github/review-models.json")
    fields(policy, "schemaVersion models")
    require(type(policy["schemaVersion"]) is int and policy["schemaVersion"] == 1, "Invalid policy")
    if args.command == "consume":
        require(os.environ["GITHUB_EVENT_NAME"] == "repository_dispatch"
                and os.environ["GITHUB_REF"] == "refs/heads/main"
                and os.environ["GITHUB_REPOSITORY"] == REPO
                and os.environ["GITHUB_RUN_ATTEMPT"] == "1", "Wrong workflow context")
        consume(GitHub(os.environ["GH_TOKEN"]), read(os.environ["GITHUB_EVENT_PATH"]),
                policy["models"], os.environ["GITHUB_SHA"], int(os.environ["GITHUB_RUN_ID"]))
    else:
        preflight(GitHub(), read(args.plan), policy["models"])
        print("Preflight verified for this plan only.")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, TypeError, KeyError, OSError, AttributeError, RecursionError):
        sys.exit("Review evidence unavailable or invalid. Stop before starting any audit.")
