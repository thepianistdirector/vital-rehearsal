"""Offline integration tests for the trusted GitHub event reader."""
import copy
import hashlib
import json
import unittest
from pathlib import Path

from test_review_bound import (ASTRA, BASE, BINDING, GitHub, HEAD, MODELS, NEON,
                               OPUS, POLICY, TIP, digest, gate, packet)

ROOT = Path(__file__).resolve().parents[1]
REPO = BINDING["repo"]
OWNER = dict(id=100, login=REPO.split("/")[0], type="User")
BODY = "Built-by: " + ASTRA + "\nBuilt-by-effort: high\n"
ARCHIVE = ROOT / ".github/grouped-reviews.json"


def record(model, verdict="APPROVE", **kw):
    data = dict(head_sha=HEAD, base_sha=BASE, pr_body_sha256=digest(BODY),
                author_model=ASTRA, author_effort="high", reviewer_model=model,
                effort="high", verdict=verdict, findings=[], round=3,
                evidence_sha256=digest(model), target_sha=TIP, author_id=100,
                target_ref="series", policy_sha=POLICY, repo=REPO, pull_number=77)
    return dict(data, **kw)


def example(fixed):
    history = packet("BUILDER_FIXED")
    steps, rows, sources = [], [], {}
    for i, item in enumerate(history["rounds"], 1):
        if not fixed and i != 3:
            continue
        parent = item["head"] if fixed else HEAD
        sources[str(i)] = dict(opus=digest(f"opus-{i}"), astra=digest(f"astra-{i}"))
        step = dict(round=i, head_sha=parent, base_sha=BASE,
                    technical=len(rows)+1, supplementary=len(rows)+2)
        steps.append(step)
        for role, model in (("opus", OPUS), ("astra", ASTRA)):
            verdict = ("APPROVE" if i == 3 else "CHANGES") if role == "opus" else (
                "FINDINGS" if fixed else "CLEAR")
            rows.append(record(model, verdict, head_sha=parent, round=i,
                               review_id=sources[str(i)][role], evidence_sha256=digest("packet"),
                               findings=[] if verdict in ("APPROVE", "CLEAR") else ["F1"]))
    pinned = dict(round=3, reviewed=parent, candidate=HEAD, base=BASE, digest=digest("packet"),
                  opus="APPROVE", astra=rows[-1]["verdict"])
    archive = dict(repository=REPO, pulls={"77": pinned}, quotaEvidence=digest("quota"), sources=sources)
    final = record(ASTRA, "RECORDED", kind="grouped_review", mode="neon-quota-outage",
                   quota_evidence_sha256=digest("quota"), evidence_sha256=pinned["digest"])
    for k in ("reviewer_model", "effort", "findings"):
        del final[k]
    if fixed:
        proof = history["corrections"][0]
        final.update(kind="builder_correction", verdict="BUILDER_FIXED", rounds=steps,
                     reviewed_parent=parent, checks="python -m unittest", check_run_id=321,
                     self_review=history["self_review"], builder=history["builder"],
                     fixes=[dict(id="F1", finding="Invalid sum", correction=proof["change"],
                                 test=proof["test"], before="accepted", after="rejected",
                                 regression=proof)])
    else:
        final.update(steps[0])
    return rows + [final], archive


class Reader(GitHub):
    def __init__(self):
        super().__init__()
        self.pr.update(number=77, user=OWNER.copy(), body=BODY, locked=False, merged=False)
        self.pr["base"]["repo"] = dict(full_name=REPO)
        self.pr["head"]["repo"] = dict(full_name=REPO)
        self.repo = dict(full_name=REPO, default_branch="main", owner=OWNER, permissions=dict(push=True))
        self.event = dict(repository=self.repo, issue=dict(number=77, pull_request={}), action="created")
        self.run = dict(id=321, event="pull_request", path=".github/workflows/ci.yml",
                        head_sha=HEAD, status="completed", conclusion="success",
                        head_repository=dict(full_name=REPO), repository=dict(full_name=REPO),
                        pull_requests=[dict(number=77, head=dict(sha=HEAD))])
        self.job = dict(name="Linux x86_64 CPython 3.12 verification", head_sha=HEAD,
                        conclusion="success", status="completed")
        self.parents = [dict(sha=digest("3")[:40])]
        self.statuses = []
        self.history = None
        self.comments = []
        self.duplicate = self.changed = False

    def workflow_history(self, *events):
        """GitHub assigns a run number before the verification job starts."""
        items = []
        for index, event in enumerate((*events, "0/completed/0"), 1):
            items.append(dict(id=2000+index, run_number=index, path=gate.WORKFLOW,
                              event="workflow_run" if "/completed/" in event else "issue_comment",
                              display_title="RB2/" + event, conclusion="success"))
        items[-1].update(id=987, conclusion=None)
        return list(reversed(items))

    def get(self, path):
        if path == "/actions/workflows/review-bound.yml/runs?per_page=100&page=1":
            items = self.history
            if items is None:
                items = self.workflow_history(*(f"77/created/{c['id']}" for c in self.comments))
            return dict(total_count=len(items), workflow_runs=items)

        if path == "":
            return self.repo
        if path == "/actions/runs/321":
            return self.run
        if path == "/actions/runs/321/jobs?per_page=100":
            return dict(total_count=1, jobs=[self.job])
        if path.startswith(f"/commits/{HEAD}/statuses?"):
            return self.statuses
        if path == "/commits/" + HEAD:
            return dict(sha=HEAD, parents=self.parents)
        if path.startswith("/pulls?"):
            return [self.pr] * (2 if self.duplicate else 1)
        if path.startswith("/issues/77/comments?"):
            if self.changed:
                self.pr["body"] += "edited"
            return self.comments
        return super().get(path)

    def load(self, rows):
        self.comments = []
        for i, row in enumerate(rows, 1):
            raw = row if isinstance(row, str) else json.dumps(row)
            body = "<!-- review-bound v1 -->\n```json\n" + raw + "\n```"
            self.comments.append(dict(id=i, body=body, user=OWNER.copy(),
                                      created_at="2026-01-01T10:00:00Z", updated_at="2026-01-01T10:00:00Z"))


class CommentTests(unittest.TestCase):
    def setUp(self):
        self.api = Reader()

    def check(self, rows=None, archive=None, result="failure", event="issue_comment"):
        api = self.api
        if rows is not None:
            api.load(rows)
        api.posts.clear()
        gate.verify(api, event, api.event, MODELS, archive or {}, POLICY, 987)
        self.assertEqual([("review-bound", result)] if result else [],
                         [(p["context"], p["state"]) for p in api.posts])

    def test_real_archive_is_exact_and_empty(self):
        self.assertEqual(hashlib.sha256(ARCHIVE.read_bytes()).hexdigest(),
                         "319b42df16716c0fc9748e423f5c475849c2727b4dea335821aec4af17030448")
        for fixed in (False, True):
            self.check(example(fixed)[0], json.loads(ARCHIVE.read_text()))

    def test_ordinary_and_revoked(self):
        votes = [record(OPUS), record(NEON)]
        self.check(votes, result="success")
        self.check([])
        for extra in ("null", "{", '{"round":1,"round":2}', record("unknown", "CHANGES"),
                      record(OPUS, "CHANGES", effort="low"), record(OPUS, "REVOKED")):
            self.check(votes + [extra])
        self.check(votes + [record(OPUS, "CHANGES"), record(OPUS)], result="success")
        for field, value in dict(author_model="codex", author_id=999, author_effort="medium",
                                 target_sha=BASE, target_ref="main", base_sha=TIP, head_sha=BASE,
                                 pr_body_sha256=digest(BODY.strip()), effort="medium", round=True,
                                 evidence_sha256=digest(NEON), findings=["unresolved"]).items():
            self.check([dict(votes[0], **{field: value}), votes[1]])
        self.check([dict(votes[0], unresolved=True), votes[1]])
        for reviewer in (ASTRA, "gpt-6.2-astra", "gpt-6.3-astra-high", NEON+"-medium", NEON+"-high"):
            self.check([record(reviewer), record(NEON)])

    def test_only_original_owner_and_unambiguous_live_state(self):
        for field, value in dict(user=dict(OWNER, id=5), updated_at="later", id=2,
                                 body="<!-- review-bound v1 -->\ninvalid").items():
            self.api.load([record(OPUS), record(NEON)])
            self.api.comments[0][field] = value
            self.check()
        self.api.duplicate = True
        self.check([record(OPUS), record(NEON)])
        self.api.duplicate = False
        self.api.changed = True
        self.check([record(OPUS), record(NEON)])
        self.api.pr["state"] = "closed"
        self.check(result=None)

    def test_external_declaration_and_effort(self):
        self.api.pr["body"] = "Plain contribution"
        votes = [record(m, author_id=201, author_model="external",
                        pr_body_sha256=digest("Plain contribution")) for m in (OPUS, NEON)]
        for v in votes:
            del v["author_effort"]
        self.api.pr["user"] = dict(id=201, type="User")
        self.check(votes, result="success")
        self.check([dict(v, author_effort="high") for v in votes])
        self.api.pr["user"] = OWNER
        self.check([dict(v, author_id=100) for v in votes])
        for effort in ("xhigh", "low", "", "HIGH"):
            self.api.pr["body"] = BODY.replace("high", effort)
            self.check([record(m, author_effort=effort, pr_body_sha256=digest(self.api.pr["body"]))
                        for m in (OPUS, NEON)], result="success" if effort == "xhigh" else "failure")

    def test_wakeup_is_not_authority(self):
        self.api.event["workflow_run"] = dict(event="pull_request", head_sha=TIP)
        self.check([], event="workflow_run", result=None)
        self.api.event["workflow_run"]["head_sha"] = HEAD
        self.check([], event="workflow_run")
        self.check([record(OPUS), record(NEON)], event="workflow_run", result="success")

    def test_pins_and_interleaved_objections(self):
        for fixed in (False, True):
            rows, archive = example(fixed)
            self.check(rows, archive, "success")
            self.check(rows, {})
            self.check([dict(rows[0], author_id=901)] + rows[1:], archive)
            self.check(rows[:-1] + [dict(rows[-1], findings=["unverified"])], archive)
            for field, value in dict(candidate=BASE, reviewed=BASE, digest=digest("other"),
                                     base=TIP, opus="CHANGES", astra="UNVERIFIED").items():
                bad = copy.deepcopy(archive)
                bad["pulls"]["77"][field] = value
                self.check(rows, bad)
            for field, value in dict(review_id=digest("wrong"), findings=["open"],
                                     verdict="NEEDS_EVIDENCE", effort="low").items():
                self.check(rows[:-3]+[dict(rows[-3], **{field:value})]+rows[-2:], archive)
            self.check(rows[:-2]+[dict(rows[-2], verdict="UNVERIFIED"), rows[-1]], archive)
            for field, value in dict(mode="other", target_sha=BASE, quota_evidence_sha256="",
                                     pr_body_sha256=digest("old"), pull_number=32, repo="other").items():
                self.check(rows[:-1]+[dict(rows[-1], **{field: value})], archive)
            self.check(rows + [record(OPUS, "CHANGES")], archive)
            bad = copy.deepcopy(rows)
            step = bad[-1]["rounds"][-1] if fixed else bad[-1]
            step["supplementary"] += 1
            for extra in ("null", dict(rows[-3], verdict="CHANGES", findings=["withdrawn"])):
                self.check(bad[:-2]+[extra]+bad[-2:], archive)

    def test_invalid_policy_identity_or_prior_withdrawal(self):
        rows, archive = example(False)
        self.check(rows, archive, event="repository_dispatch", result=None)
        bad = copy.deepcopy(rows)
        bad[-1]["reviewer_model"] = ASTRA
        self.check(bad, archive)
        rows, archive = example(True)
        self.check([record(OPUS, "CHANGES")] + rows, archive)
        for i in range(6):
            bad = copy.deepcopy(rows)
            bad[i]["pr_body_sha256"] = digest("other")
            self.check(bad, archive)
        bad = copy.deepcopy(rows)
        bad[1].update(verdict="UNVERIFIED", findings=["F1"])
        self.check(bad, archive)
        bad = copy.deepcopy(rows)
        bad[1].update(findings=["missing-fix"])
        self.check(bad, archive)
        bad = copy.deepcopy(rows)
        bad[-1]["fixes"][0]["regression"]["before"]["result"] = "PASS"
        self.check(bad, archive)
        self.api.load(rows)
        self.api.comments[2]["user"]["id"] += 1
        self.check(archive=archive)
        self.api.load(rows)
        self.api.comments[4]["updated_at"] = "2026-01-02T10:00:00Z"
        self.check(archive=archive)
        self.api.ancestor = False
        self.check(rows, archive)

    def test_cannot_skip_current_head_objection_before_technical(self):
        rows, archive = example(True)
        for step in rows[-1]["rounds"]:
            step["technical"] += 1
            step["supplementary"] += 1
        self.check([record(NEON, "CHANGES")] + rows, archive)

    def test_no_automatic_pass_when_owner_deletes_or_edits_a_withdrawal(self):
        self.api.load([record(OPUS), record(NEON), record(OPUS, "CHANGES")])
        removed = self.api.comments.pop()
        self.api.event.update(action="deleted", comment=removed)
        self.check()
        removed["body"], prior = "Changed", removed["body"]
        self.api.event.update(action="edited", changes={"body": {"from": prior}})
        self.check()
        self.api.statuses = [dict(self.api.posts[0], creator={"login": "github-actions[bot]"})]
        self.api.event.update(action="created")
        self.check()
        for item in self.api.comments:
            item["id"] += 3
        self.check(result="success")

    def test_normal_correction_needs_two_current_votes(self):
        rows, _ = example(True)
        for field in ("mode", "quota_evidence_sha256"):
            del rows[-1][field]
        self.check(rows)
        both = rows + [record(OPUS), record(NEON)]
        self.check(both, result="success")
        both[-3]["fixes"] = []
        self.check(both)

    def test_external_preflight_requires_real_author_and_owner_path(self):
        api = GitHub()
        api.pr["body"] = "An external change"
        api.pr["user"]["type"] = "User"
        plan = dict(packet("PREFLIGHT"), author=dict(model="external", effort=None))
        api.receipt()
        gate.preflight(api, plan, MODELS)
        api.pr["locked"] = True
        with self.assertRaises(gate.Rejected):
            gate.preflight(api, plan, MODELS)
        api.pr["locked"] = False
        api.pr["user"] = OWNER
        with self.assertRaises(gate.Rejected):
            gate.preflight(api, plan, MODELS)

    def test_no_policy_self_authorization_even_with_a_pin(self):
        rows, archive = example(False)
        archive["pulls"]["32"] = archive["pulls"].pop("77")
        for row in rows:
            row.update(pull_number=32)
        with self.assertRaises(gate.Rejected):
            gate.decision(self.api, dict(enumerate(rows, 1)), dict(BINDING, pr=32, author_id=100),
                          dict(model=ASTRA, effort="high"), digest(BODY), 100, MODELS, archive)

    def test_live_reads_fail_closed_during_change(self):
        from unittest.mock import patch
        original = self.api.get
        for path in ("/branches/main", "/branches/series", "/issues/77/comments?per_page=100&page=1"):
            seen = []
            def changed(route):
                value = original(route)
                if route == path:
                    seen.append(route)
                    if len(seen) > 1:
                        return [] if "comments" in route else {"commit": {"sha": HEAD}}
                return value
            with patch.object(self.api, "get", changed):
                self.check([record(OPUS), record(NEON)])
            self.assertGreater(len(seen), 1)

    def test_author_declarations_do_not_supply_votes(self):
        for body in ("Built-by: OpenAI Codex", BODY + "Built-by: gpt-6.2-astra",
                     BODY + "Built-by-effort: low", BODY + "Built-by: " + ASTRA,
                     "Built-by: gpt-6.2-astra\nBuilt-by-effort: high"):
            self.api.pr["body"] = body
            self.check([record(m, pr_body_sha256=digest(body)) for m in (OPUS, NEON)])
        self.api.pr["body"] = BODY + "Grouped review evidence APPROVE"
        self.check([])

    def test_parent_ci_and_every_fix(self):
        rows, archive = example(True)
        for key in ("before", "after", "id", "test", "finding", "correction", "regression"):
            bad = copy.deepcopy(rows)
            del bad[-1]["fixes"][0][key]
            self.check(bad, archive)
        for i in range(6):
            bad = copy.deepcopy(rows)
            bad[i]["review_id"] = digest("swapped")
            self.check(bad, archive)
        for field, value in dict(id=322, repository={}, head_repository={}, conclusion="failure",
                                 path="other", head_sha=BASE, pull_requests=[], event="push").items():
            self.api = Reader()
            self.api.run[field] = value
            self.check(rows, archive)
        self.api = Reader()
        self.api.job["conclusion"] = "skipped"
        self.check(rows, archive)
        self.api = Reader()
        self.api.parents.append(dict(sha=TIP))
        self.check(rows, archive)


class WithdrawalTests(unittest.TestCase):
    def setUp(self):
        self.api = Reader()
        self.api.load([record(OPUS), record(NEON)])
        self.api.history = self.api.workflow_history(
            "77/created/1", "77/created/2", "77/created/3", "77/deleted/3")
        self.api.event["workflow_run"] = dict(event="pull_request", head_sha=HEAD, pull_requests=[])

    def result(self):
        self.api.posts.clear()
        gate.verify(self.api, "workflow_run", self.api.event, MODELS, {}, POLICY, 987)
        self.assertEqual(len(self.api.posts), 1)
        return self.api.posts[0]["state"]

    def test_lost_queued_deletion(self):
        self.api.history[1]["conclusion"] = "cancelled"
        self.assertEqual(self.result(), "failure")

    def test_failed_first_read_no_status(self):
        self.api.history[1]["conclusion"] = "failure"
        self.assertEqual(self.result(), "failure")

    def test_closed_then_reopened(self):
        self.api.pr["state"] = "closed"
        self.api.event.update(action="deleted", comment=dict(id=3, user=OWNER, body=gate.MARKER))
        gate.verify(self.api, "issue_comment", self.api.event, MODELS, {}, POLICY, 986)
        self.assertEqual(self.api.posts, [])
        self.api.event = dict(repository=self.api.repo, workflow_run=self.api.event["workflow_run"])
        self.api.pr["state"] = "open"
        self.assertEqual(self.result(), "failure")

    def test_return_to_previous_head(self):
        self.api.statuses = []
        self.api.history[1]["head_sha"] = POLICY
        self.assertEqual(self.result(), "failure")

    def test_missing_objection_even_without_deletion_run(self):
        self.api.history = self.api.workflow_history("77/created/1", "77/created/2", "77/created/3")
        self.assertEqual(self.result(), "failure")

    def test_missing_history_or_gap(self):
        self.api.history.pop(1)
        self.assertEqual(self.result(), "failure")
        self.api.history = []
        self.assertEqual(self.result(), "failure")

    def test_late_edit_of_old_record(self):
        self.api.history = self.api.workflow_history(
            "77/created/1", "77/created/2", "77/edited/1")
        self.assertEqual(self.result(), "failure")

    def test_unavailable_history_is_not_a_vote(self):
        from unittest.mock import patch
        original = self.api.get
        def broken(path):
            if path.startswith("/actions/workflows/"):
                raise OSError("read interrupted")
            return original(path)
        with patch.object(self.api, "get", broken):
            self.assertEqual(self.result(), "failure")

    def test_fork_and_comment_share_pr_queue(self):
        workflow = (ROOT / gate.WORKFLOW).read_text()
        self.assertNotIn("github.event.workflow_run.pull_requests", workflow)
        self.assertIn("group: review-bound-${{ needs.resolve.outputs.pr }}", workflow)
        self.assertIn("run-name: RB2/", workflow)
        self.assertNotIn("github.run_id", workflow)
        self.assertEqual(gate.resolve(self.api, "workflow_run", self.api.event), 77)
        self.assertEqual(gate.resolve(self.api, "issue_comment", self.api.event), 77)

    def test_new_pair_after_withdrawal_and_other_pr_isolation(self):
        for c in self.api.comments:
            c["id"] += 3
        self.api.history = self.api.workflow_history(
            "77/created/3", "77/deleted/3", "77/created/4", "77/created/5", "99/deleted/8")
        self.assertEqual(self.result(), "success")

    def test_campaign_effort_for_ordinary_reviews(self):
        for author, reviewer, second in ((OPUS, ASTRA, NEON), (ASTRA, NEON, OPUS)):
            body = BODY.replace(ASTRA, author)
            self.api.pr["body"] = body
            self.api.history = None
            for effort in ("medium", "high"):
                self.api.load([record(m, author_model=author, pr_body_sha256=digest(body),
                                      effort=effort if m == reviewer else "high")
                               for m in (reviewer, second)])
                with self.subTest(reviewer=reviewer, effort=effort):
                    self.assertEqual(self.result(), "success" if effort == "high" else "failure")

    def test_newer_objection_during_final_check(self):
        from unittest.mock import patch
        original = self.api.get
        self.api.history = self.api.workflow_history("77/created/1", "77/created/2")
        reads = []
        def moving(path):
            if path.startswith("/actions/workflows/"):
                if reads:
                    self.api.history.insert(0, dict(self.api.history[0], id=999,
                        run_number=4, event="issue_comment", display_title="RB2/77/deleted/3"))
                reads.append(path)
            return original(path)
        with patch.object(self.api, "get", moving):
            self.assertEqual(self.result(), "failure")

    def test_no_fallback_to_ambiguous_fork_head(self):
        self.api.duplicate = True
        self.assertEqual(self.result(), "failure")
