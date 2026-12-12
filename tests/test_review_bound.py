"""Exercise the owner receipt consumer with synthetic GitHub responses."""
import base64
import copy
import hashlib
import json
import sys
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
try:
    import review_bound as gate
finally:
    sys.path.pop(0)


def digest(value):
    return hashlib.sha256(value.encode()).hexdigest()


def model(name):
    return {"model": name, "effort": "high"}


OPUS, ASTRA, NEON = "claude-opus-5-5", "gpt-6.3-astra", "gemini-4-neon"


def approval(name):
    return dict(model(name), verdict="APPROVE", head=HEAD, merge_base=BASE,
                evidence=digest(name))


HEAD, BASE, TIP, POLICY = (digest(k)[:40] for k in ("head", "base", "tip", "main"))
BINDING = dict(repo="thepianistdirector/vital-rehearsal", pr=77, author_id=200,
               head=HEAD, target="series", tip=TIP, merge_base=BASE, policy=POLICY)
OWNER = {"id": 100, "type": "User"}
MODELS = json.loads((ROOT / ".github/review-models.json").read_text())["models"]


def packet(kind="APPROVALS"):
    result = dict(schema=1, kind=kind, binding=BINDING.copy(), author=model(ASTRA))
    if kind == "APPROVALS":
        result["reviews"] = [approval(OPUS), approval(NEON)]
    if kind == "PREFLIGHT":
        result.update(route="APPROVALS", reviewers=[model(OPUS), model(NEON)])
    if kind == "BUILDER_FIXED":
        history = []
        for i in (1, 2, 3):
            history.append(dict(
                round=i, head=digest(str(i))[:40], merge_base=BASE,
                opus=dict(model(OPUS), verdict="CHANGES" if i == 1 else "NEEDS_EVIDENCE",
                          findings=["F1"], evidence=digest(f"opus-{i}")),
                astra=dict(model(ASTRA), verdict="FINDINGS" if i == 1 else "CLEAR",
                           findings=["F1"] if i == 1 else [], evidence=digest(f"astra-{i}"))))
        result.update(builder=model(ASTRA), rounds=history,
                      self_review=dict(head=HEAD, evidence=digest("diff review")), corrections=[dict(
            finding="F1", change="Check totals before rendering.", test="python -m unittest tests.test_total",
            before=dict(head=history[-1]["head"], result="FAIL", evidence=digest("failure")),
            after=dict(head=HEAD, result="PASS", evidence=digest("success")))])
    return result


class GitHub:
    def __init__(self):
        self.posts = []
        self.pr = {"state": "open", "number": 77, "merged": False, "locked": False,
                   "user": {"id": 200}, "head": {"sha": HEAD},
                   "base": {"sha": TIP, "ref": "series", "repo": {"full_name": gate.REPO}},
                   "body": "Built-by: gpt-6.3-astra\nBuilt-by-effort: high",
                   "draft": False}
        self.merge_base = BASE
        self.ancestor = True
        self.active = True
        self.main = POLICY
        self.proof = None
        self.actor = OWNER
        self.workflow_id = 5
        self.conclusion = "failure"

    def viewer(self):
        return self.actor["id"]

    def get(self, path):
        if path == "":
            return dict(full_name=BINDING["repo"], default_branch="main", owner=OWNER.copy(), permissions=dict(push=True))
        if path == "/pulls/77":
            return copy.deepcopy(self.pr)
        if path == "/branches/main":
            return {"commit": {"sha": self.main}}
        if path == "/branches/series":
            return {"commit": {"sha": TIP}}
        if path.startswith("/compare/"):
            a, b = path[9:].split("...")
            sha = self.merge_base if a == TIP or not self.ancestor else a
            return {"merge_base_commit": {"sha": sha}}
        if path == "/actions/workflows/review-bound.yml":
            return {"id": 5, "state": "active" if self.active else "disabled_manually",
                    "path": ".github/workflows/review-bound.yml"}
        if path == f"/commits/{HEAD}/statuses?per_page=100":
            return [self.proof] if self.proof else []
        if path == "/issues/77/comments?per_page=1":
            return []
        if path.startswith("/contents/"):
            file = path.split("?")[0][10:]
            return dict(content=base64.b64encode((ROOT / file).read_bytes()))
        if path == "/actions/runs/123":
            return dict(head_sha=POLICY, path=gate.WORKFLOW, workflow_id=self.workflow_id,
                        event="issue_comment", status="completed", conclusion=self.conclusion, run_attempt=1)
        raise AssertionError(path)

    def post(self, path, data):
        assert path == f"/statuses/{HEAD}"
        self.posts.append(data)

    def receipt(self):
        binding, author, body = gate.snapshot(self, self.pr, 100, POLICY)
        self.proof = dict(context="review-bound", state="failure",
                          description=gate.MISSING + " " + gate.fingerprint([binding, body]),
                          target_url=gate.RUN_URL + "123", creator={"login": "github-actions[bot]"},
                          created_at=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))


class ReviewBoundTests(unittest.TestCase):
    def setUp(self):
        self.api = GitHub()

    def consume(self, data, models=MODELS):
        actual = gate.live(self.api, 77, POLICY)
        return gate.validate_receipt(self.api, data, models, actual)

    def rejected(self, data, models=MODELS):
        self.api.posts.clear()
        with self.assertRaises(gate.Rejected):
            self.consume(data, models)
        self.assertFalse(any(x["state"] == "success" for x in self.api.posts))

    def test_current_cross_family_only(self):
        data = packet()
        self.assertEqual(self.consume(data), "APPROVALS")
        data["author"] = model(OPUS)
        data["reviews"] = [approval(ASTRA), approval(NEON)]
        self.assertEqual(self.consume(data), "APPROVALS")

    def test_empty_partial_duplicate_same_family_and_supplementary_are_blocked(self):
        for reviews in [[], [approval(OPUS)], [approval(OPUS)] * 2,
                        [approval(OPUS), approval(ASTRA)],
                        [approval(NEON), approval("gemini-4-neon-high")],
                        [approval(OPUS), dict(approval(NEON), verdict="CLEAR")],
                        [approval(OPUS), dict(approval(NEON), evidence=digest(OPUS))]]:
            self.rejected(dict(packet(), reviews=reviews))
        for field in packet():
            data = packet()
            del data[field]
            self.rejected(data)
        self.rejected(dict(packet(), schema=True))
        self.rejected(dict(packet(), bypass=True))

    def test_identity_effort_and_exact_digest(self):
        for name in ("unknown", "gpt-6.2-astra", "gemini-4-neon-medium", "GEMINI-4-NEON"):
            self.rejected(dict(packet(), author=model(name)))
            self.rejected(dict(packet(), reviews=[approval(OPUS), approval(name)]))
        for change in [dict(effort=x) for x in ("medium", "HIGH", "", True, None)] + [
                dict(evidence="1c4ba4ee2d540522"), dict(head=TIP), dict(merge_base=TIP)]:
            self.rejected(dict(packet(), reviews=[approval(OPUS), dict(approval(NEON), **change)]))
        self.rejected(dict(packet(), author=dict(model(ASTRA), effort="medium")))
        self.rejected(packet(), dict(MODELS, unknown="google"))
        self.rejected(packet(), dict(MODELS, **{NEON: "openai"}))

    def test_owner_binding_and_moving_target(self):
        for field, value in dict(repo="other", author_id=201, head=BASE, tip=HEAD,
                                 target="main", merge_base=TIP, policy=HEAD, pr=True).items():
            self.rejected(dict(packet(), binding=dict(BINDING, **{field: value})))
        self.api.pr["user"]["id"] = 201
        self.rejected(packet())
        self.assertFalse(self.api.posts)
        self.api.pr["user"]["id"] = 200
        self.api.main = HEAD
        self.rejected(packet())
        self.api.main = POLICY
        self.api.pr["head"]["sha"] = TIP
        self.rejected(packet())

    def test_builder_receipt_preserves_verdicts_and_cannot_approve(self):
        data = packet("BUILDER_FIXED")
        original = copy.deepcopy(data)
        self.assertEqual(self.consume(data), "BUILDER_FIXED")
        self.assertEqual(data, original)
        self.assertFalse(any(x["state"] == "success" for x in self.api.posts))
        self.api.ancestor = False
        self.rejected(data)

    def test_builder_needs_three_real_rounds_and_paired_tests(self):
        for change in (
            lambda d: d["rounds"].pop(),
            lambda d: d["rounds"].append(d["rounds"][-1]),
            lambda d: d["rounds"][1].update(round=1),
            lambda d: d["rounds"][1].update(merge_base=HEAD),
            lambda d: d["rounds"][1].pop("astra"),
            lambda d: d["rounds"][1]["astra"].update(verdict="APPROVE"),
            lambda d: d["rounds"][2]["opus"].update(model=ASTRA),
            lambda d: d["rounds"][2]["opus"].update(effort="medium"),
            lambda d: d["rounds"][2]["opus"].update(findings=[]),
            lambda d: d["rounds"][1]["opus"].update(findings=["unresolved"]),
            lambda d: d["rounds"][2]["opus"].update(evidence=d["rounds"][1]["opus"]["evidence"]),
            lambda d: d.update(builder=model(OPUS)),
            lambda d: d.pop("self_review"),
            lambda d: d["self_review"].update(head=TIP),
            lambda d: d.update(corrections=[]),
            lambda d: d["corrections"][0].update(change=" "),
            lambda d: d["corrections"][0].pop("before"),
            lambda d: d["corrections"][0]["before"].update(result="PASS"),
            lambda d: d["corrections"][0]["after"].update(head=BASE),
            lambda d: d["corrections"][0]["after"].update(result="FAIL"),
        ):
            data = packet("BUILDER_FIXED")
            change(data)
            self.rejected(data)

    def test_preflight_requires_live_owner_consumer_and_exact_receipt(self):
        data = packet("PREFLIGHT")
        def check():
            gate.preflight(self.api, data, MODELS)
        with self.assertRaises(gate.Rejected):
            check()
        self.api.receipt()
        self.assertFalse(self.api.posts)
        check()
        self.api.active = False
        with self.assertRaises(gate.Rejected):
            check()
        self.api.active = True
        self.api.actor = {"id": 999}
        with self.assertRaises(gate.Rejected):
            check()
        self.api.actor = OWNER
        self.api.proof["created_at"] = "2001-01-01T01:00:00Z"
        with self.assertRaises(gate.Rejected):
            check()
        self.rejected(dict(data, reviewers=[model(OPUS), model(ASTRA)]))
        self.rejected(dict(data, reviewers=[model(OPUS), model("unknown")]))
        self.api.receipt()
        data.update(route="GROUPED", reviewers=[model(OPUS), model(ASTRA)])
        with self.assertRaises(gate.Rejected):
            check()

    def test_retired_identity_stays_historical_and_supplementary_cannot_approve(self):
        old = dict(packet("BUILDER_FIXED"), author=model("gpt-6.2-astra"))
        self.assertEqual(self.consume(old), "BUILDER_FIXED")
        self.assertFalse(self.api.posts)
        self.assertEqual(old["author"]["model"], "gpt-6.2-astra")
        self.rejected(dict(packet("PREFLIGHT"), author=old["author"]))
        self.rejected(dict(packet(), reviews=[approval("gpt-6.2-astra"), approval(NEON)]))
        self.rejected(dict(packet("BUILDER_FIXED"), reviews=[approval(OPUS), approval(NEON)]))

    def test_missing_or_contradictory_metadata_cannot_approve(self):
        self.api.pr["body"] = json.dumps(packet())
        self.api.pr["models"] = dict(MODELS, attacker="anthropic")
        self.rejected(dict(packet(), reviews=[]))
        self.rejected(dict(packet(), reviews=[approval("attacker"), approval(NEON)]))
        self.api.pr["state"] = "closed"
        self.rejected(packet())
        self.api.pr["state"] = "open"
        self.api.merge_base = HEAD
        self.rejected(packet())
        self.api.merge_base = BASE
        self.rejected(dict(packet(), kind="not-a-consumer"))
        with self.assertRaises(gate.Rejected):
            json.loads('{"author":"a","author":"b"}', object_pairs_hook=gate.unique_fields)

    def test_invalid_probe_or_unrelated_workflow_cannot_enable_an_audit(self):
        plan = packet("PREFLIGHT")
        self.api.receipt()
        original = self.api.proof
        for mutation in (dict(target_url="https://example.org/123"),
                         dict(creator={"login": "somebody"}), dict(description="wrong"),
                         dict(state="pending")):
            self.api.proof = dict(original, **mutation)
            with self.assertRaises(gate.Rejected):
                gate.preflight(self.api, plan, MODELS)
        self.api.proof = original
        self.api.workflow_id = 6
        with self.assertRaises(gate.Rejected):
            gate.preflight(self.api, plan, MODELS)
        self.api.workflow_id = 5
        self.api.conclusion = "startup_failure"
        with self.assertRaises(gate.Rejected):
            gate.preflight(self.api, plan, MODELS)
        self.api.conclusion = "failure"
        self.api.main = TIP
        with self.assertRaises(gate.Rejected):
            gate.preflight(self.api, plan, MODELS)

    def test_consumer_has_only_trusted_triggers_and_never_checks_out_a_pr(self):
        text = (ROOT / ".github/workflows/review-bound.yml").read_text()
        for required in ("issue_comment:", "workflow_run:", "statuses: write", "contents: read",
                         "ref: ${{ github.sha }}", "persist-credentials: false",
                         "python3 -I tools/review_bound.py consume"):
            self.assertIn(required, text)
        for forbidden in ("pull_request_target", "repository_dispatch:", "pull_request:", "workflow_dispatch:",
                          "contents: write", "client_payload.", "github.event.pull_request"):
            self.assertNotIn(forbidden, text)
        metadata = (ROOT / ".github/workflows/review-metadata.yml").read_text()
        self.assertIn("permissions: {}", metadata)
        self.assertIn("types: [edited]", metadata)
        self.assertNotRegex(metadata, "checkout|write|script:|artifact")
