import hashlib
import json
import re
from pathlib import Path


def test_task_ledger_matches_every_approved_subtask():
    root = Path(__file__).resolve().parents[1]
    plan = (root / "STEMCUT_STEREO_DEVELOPMENT_PLAN.md").read_bytes()
    ledger = json.loads((root / "docs/task-status.json").read_text())
    ids = re.findall(r"^- \[ \] (SC-\d{2}\.\d{2}\.\d+) ", plan.decode(), re.M)
    assert ledger["plan_sha256"] == hashlib.sha256(plan).hexdigest()
    assert len(ids) == len(set(ids)) == len(ledger["tasks"])
    assert set(ids) == {t["id"] for t in ledger["tasks"]}
    states = {
        "not_started",
        "in_progress",
        "blocked",
        "implemented_unverified",
        "verified",
        "deferred_approved",
    }
    for task in ledger["tasks"]:
        assert task["status"] in states
        assert set(task) == {
            "id",
            "title",
            "depends_on",
            "status",
            "owner",
            "commit",
            "tests",
            "evidence",
            "blocker",
            "next_action",
        }
        for evidence in task["evidence"]:
            assert (root / evidence).is_file()
