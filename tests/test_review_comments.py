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
        self.comments = []
        self.duplicate = self.changed = False

    def get(self, path):
        if path == "":
            return self.repo
        if path == "/actions/runs/321":
            return self.run
        if path == "/actions/runs/321/jobs?per_page=100":
            return dict(total_count=1, jobs=[self.job])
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
