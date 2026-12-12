"""Exercise the owner receipt consumer with synthetic GitHub responses."""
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
        self.pr = {"state": "open", "user": {"id": 200}, "head": {"sha": HEAD},
                   "base": {"sha": TIP, "ref": "series"}, "body": "APPROVE",
                   "draft": False}
        self.merge_base = BASE
        self.ancestor = True
        self.active = True
        self.main = POLICY
        self.proof = None
        self.actor = OWNER
        self.move = False

    def get(self, path):
        if path == "":
            return dict(full_name=BINDING["repo"], default_branch="main", owner=OWNER.copy())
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
            return {"state": "active" if self.active else "disabled_manually",
                    "path": ".github/workflows/review-bound.yml"}
        if path == f"/commits/{HEAD}/status":
            return {"statuses": [self.proof] if self.proof else []}
        if path == "/actions/runs/123":
            return dict(actor=self.actor, head_sha=POLICY, path=".github/workflows/review-bound.yml",
                        event="repository_dispatch", conclusion="success", run_attempt=1)
        raise AssertionError(path)

    def post(self, path, data):
        assert path == f"/statuses/{HEAD}"
        self.posts.append(data)
        if self.move:
            self.pr["head"]["sha"] = digest("moved")[:40]
        if data["context"] == "review-bound/preflight":
            self.proof = dict(data, creator={"login": "github-actions[bot]"},
                              created_at=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))


class ReviewBoundTests(unittest.TestCase):
    def setUp(self):
        self.api = GitHub()
        self.event = dict(action="review-bound", sender=OWNER.copy(),
                          repository=dict(full_name=BINDING["repo"], default_branch="main",
                                          owner=OWNER.copy()))

    def consume(self, data, models=MODELS):
        gate.consume(self.api, dict(self.event, client_payload=data), models, POLICY, 123)

    def rejected(self, data, models=MODELS):
        self.api.posts.clear()
        with self.assertRaises(gate.Rejected):
            self.consume(data, models)
        self.assertFalse(any(x["state"] == "success" for x in self.api.posts))

    def test_current_cross_family_only(self):
        data = packet()
        self.consume(data)
        self.assertEqual(self.api.posts[-1]["context"], "review-bound")
        self.assertEqual(self.api.posts[-1]["state"], "success")
        data["author"] = model(OPUS)
        data["reviews"] = [approval(ASTRA), approval(NEON)]
        self.consume(data)
        self.assertEqual(self.api.posts[-1]["state"], "success")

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
        self.event["sender"]["id"] = 201
        self.rejected(packet())
        self.assertFalse(self.api.posts)
        self.event["sender"]["id"] = 100
        self.api.main = HEAD
        self.rejected(packet())
        self.api.main = POLICY
        self.api.move = True
        self.rejected(packet())

    def test_builder_receipt_preserves_verdicts_and_cannot_approve(self):
        data = packet("BUILDER_FIXED")
        original = copy.deepcopy(data)
        self.consume(data)
        self.assertEqual(data, original)
        self.assertEqual(self.api.posts[-1]["context"], "review-bound")
        self.assertEqual(self.api.posts[-1]["state"], "pending")
        self.assertIn("BUILDER_FIXED", self.api.posts[-1]["description"])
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
        self.consume(data)
        self.assertEqual([x["context"] for x in self.api.posts], ["review-bound/preflight"])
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
        self.consume(dict(data, route="GROUPED", reviewers=[model(OPUS), model(ASTRA)]))
        with self.assertRaises(gate.Rejected):
            check()

    def test_retired_identity_stays_historical_and_supplementary_cannot_approve(self):
        old = dict(packet("BUILDER_FIXED"), author=model("gpt-6.2-astra"))
        self.consume(old)
        self.assertEqual(self.api.posts[-1]["state"], "pending")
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
        self.event["action"] = "not-a-consumer"
        self.rejected(packet())
        with self.assertRaises(gate.Rejected):
            json.loads('{"author":"a","author":"b"}', object_pairs_hook=gate.unique_fields)

    def test_invalid_probe_or_unrelated_workflow_cannot_enable_an_audit(self):
        plan = packet("PREFLIGHT")
        self.consume(plan)
        original = self.api.proof
        for mutation in (dict(target_url="https://example.org/123"),
                         dict(creator={"login": "somebody"}), dict(description="wrong"),
                         dict(state="pending")):
            self.api.proof = dict(original, **mutation)
            with self.assertRaises(gate.Rejected):
                gate.preflight(self.api, plan, MODELS)
        self.api.proof = original
        self.api.main = TIP
        with self.assertRaises(gate.Rejected):
            gate.preflight(self.api, plan, MODELS)

    def test_consumer_has_one_trusted_trigger_and_never_checks_out_a_pr(self):
        text = (ROOT / ".github/workflows/review-bound.yml").read_text()
        for required in ("repository_dispatch:", "statuses: write", "contents: read",
                         "ref: ${{ github.sha }}", "persist-credentials: false",
                         "python3 -I tools/review_bound.py consume"):
            self.assertIn(required, text)
        for forbidden in ("pull_request_target", "pull_request:", "workflow_dispatch:",
                          "contents: write", "client_payload.", "github.event.pull_request"):
            self.assertNotIn(forbidden, text)
