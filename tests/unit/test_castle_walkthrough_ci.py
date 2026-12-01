from pathlib import Path

import yaml


ROOT = Path(__file__).resolve().parents[2]


def test_castle_walkthrough_ci_runs_the_documented_public_installs_and_demo():
    workflow = yaml.load(
        (ROOT / ".github/workflows/castle-walkthrough.yml").read_text(),
        Loader=yaml.BaseLoader,
    )
    assert {"pull_request", "push"} <= set(workflow["on"])
    job = workflow["jobs"]["walkthrough"]
    assert {cell["runner"] for cell in job["strategy"]["matrix"]["include"]} == {
        "ubuntu-24.04",
        "ubuntu-24.04-arm",
    }

    commands = "\n".join(step.get("run", "") for step in job["steps"])
    guide = (ROOT / "docs/castle-pipeline-patterns.md").read_text()
    for source in (commands, guide):
        assert source.count("--index-url https://pypi.org/simple") == 2
        assert "--require-hashes -r dependencies/castle-worker.lock" in source
        assert "--no-deps --require-hashes -r dependencies/castle-adapter.lock" in source
        assert "examples/castle_memory_demo.py --enable --prosaic-castle" in source
        assert '--worker-python "$WORKER_PY"' in source
