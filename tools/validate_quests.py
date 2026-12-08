#!/usr/bin/env python3
"""Validate Vital Rehearsal's Tanduna contributor quests catalog without third-party dependencies."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

QUEST_ID = re.compile(r"\AVR-Q[0-9]{2,}\Z")
ISSUE_URL = re.compile(r"\Ahttps://github\.com/thepianistdirector/vital-rehearsal/issues/[1-9][0-9]*\Z")
ALLOWED_DIFFICULTIES = {"easy", "medium", "hard"}
ALLOWED_QUARTERS = {"Q1", "Q2", "Q3", "Q4"}
REQUIRED_FIELDS = (
    "id",
    "title",
    "quarter",
    "milestone",
    "roadmap_tasks",
    "github_issue",
    "objective",
    "acceptance_criteria",
    "scope_paths",
    "test_command",
    "expected_deliverable",
    "difficulty",
    "good_first_issue",
)


def _nonempty_str(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _safe_repo_relpath(raw: str, root: Path) -> bool:
    if not raw or raw.startswith("/") or "\\" in raw:
        return False
    parts = Path(raw).parts
    if not parts or any(part in ("..", "") for part in parts):
        return False
    resolved = (root / raw).resolve()
    try:
        resolved.relative_to(root.resolve())
    except ValueError:
        return False
    return True


def _load_plan_tasks(root: Path) -> dict[str, int]:
    plan_path = root / "plan" / "tasks.json"
    if not plan_path.is_file():
        return {}
    plan = json.loads(plan_path.read_text(encoding="utf-8"))
    return {
        task["id"]: task["wave"]
        for task in plan.get("tasks", [])
        if isinstance(task, dict) and isinstance(task.get("id"), str) and type(task.get("wave")) is int
    }


def validate_data(data: object, root: Path) -> list[str]:
    errors: list[str] = []
    if not isinstance(data, dict):
        return ["tanduna/quests.json must contain a JSON object"]
    if data.get("schemaVersion") != 1:
        errors.append("tanduna/quests.json: schemaVersion must be integer 1")
    if data.get("project") != "vital-rehearsal":
        errors.append("tanduna/quests.json: project must be vital-rehearsal")
    quests = data.get("quests")
    if not isinstance(quests, list) or not (6 <= len(quests) <= 12):
        errors.append("tanduna/quests.json: quests must contain 6 to 12 entries")
        return errors

    plan_tasks = _load_plan_tasks(root)
    if not plan_tasks:
        errors.append("tanduna/quests.json: canonical plan/tasks.json unavailable or empty; cannot verify roadmap_tasks")
    seen_ids: set[str] = set()
    seen_issues: set[str] = set()
    good_first = 0
    for idx, quest in enumerate(quests):
        if not isinstance(quest, dict):
            errors.append(f"quests[{idx}]: must be an object")
            continue
        for field in REQUIRED_FIELDS:
            if field not in quest:
                errors.append(f"quests[{idx}]: missing required field {field}")
        qid = quest.get("id")
        if not isinstance(qid, str) or not QUEST_ID.fullmatch(qid):
            errors.append(f"quests[{idx}]: invalid quest id {qid!r}")
        elif qid in seen_ids:
            errors.append(f"quests[{idx}]: duplicate quest id {qid}")
        else:
            seen_ids.add(qid)
        for text_field in ("title", "objective", "test_command", "expected_deliverable", "milestone"):
            if text_field in quest and not _nonempty_str(quest[text_field]):
                errors.append(f"{qid or idx}: {text_field} must be a non-empty string")
        issue = quest.get("github_issue")
        if not isinstance(issue, str) or not ISSUE_URL.fullmatch(issue):
            errors.append(f"{qid or idx}: github_issue must be a numbered vital-rehearsal GitHub issue URL")
        elif issue in seen_issues:
            errors.append(f"{qid or idx}: duplicate github_issue {issue}")
        else:
            seen_issues.add(issue)
        rtasks = quest.get("roadmap_tasks")
        if not isinstance(rtasks, list) or not rtasks or not all(_nonempty_str(t) for t in rtasks):
            errors.append(f"{qid or idx}: roadmap_tasks must be a non-empty list of canonical task IDs")
        elif plan_tasks:
            for tid in rtasks:
                if tid not in plan_tasks:
                    errors.append(f"{qid or idx}: unknown roadmap_tasks id {tid!r}")
                elif quest.get("milestone") != f"W{plan_tasks[tid]}":
                    errors.append(
                        f"{qid or idx}: milestone {quest.get('milestone')!r} disagrees with {tid} wave W{plan_tasks[tid]}"
                    )
        ac = quest.get("acceptance_criteria")
        if not isinstance(ac, list) or not ac or not all(_nonempty_str(item) for item in ac):
            errors.append(f"{qid or idx}: acceptance_criteria must be a non-empty list of strings")
        scopes = quest.get("scope_paths")
        if (
            not isinstance(scopes, list)
            or not scopes
            or not all(_nonempty_str(p) and _safe_repo_relpath(p, root) for p in scopes)
        ):
            errors.append(f"{qid or idx}: scope_paths must be non-empty safe repository-relative paths")
        diff = quest.get("difficulty")
        if diff not in ALLOWED_DIFFICULTIES:
            errors.append(f"{qid or idx}: difficulty must be one of {sorted(ALLOWED_DIFFICULTIES)}")
        quarter = quest.get("quarter")
        if quarter not in ALLOWED_QUARTERS:
            errors.append(f"{qid or idx}: quarter must be one of {sorted(ALLOWED_QUARTERS)}")
        gfi = quest.get("good_first_issue")
        if not isinstance(gfi, bool):
            errors.append(f"{qid or idx}: good_first_issue must be a boolean")
        elif gfi:
            good_first += 1

    if good_first == 0:
        errors.append("tanduna/quests.json: at least one quest must set good_first_issue=true")
    return errors


def validate(root: Path) -> tuple[list[str], int]:
    root = root.resolve()
    path = root / "tanduna" / "quests.json"
    if not path.is_file():
        return [f"missing required file: {path}"], 0
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        return [f"invalid JSON in {path}: {exc}"], 0
    errors = validate_data(data, root)
    count = len(data.get("quests", [])) if isinstance(data, dict) and isinstance(data.get("quests"), list) else 0
    return errors, count


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent.parent)
    args = parser.parse_args()
    errors, count = validate(args.root)
    if errors:
        print(f"Quest validation FAILED ({len(errors)} issue(s)):")
        for err in errors:
            print(f"- {err}")
        return 1
    print(f"Quest validation PASS: {count} contributor quests verified.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
