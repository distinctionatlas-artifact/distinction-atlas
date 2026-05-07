#!/usr/bin/env python3
"""Run the reviewer-facing DistinctionAtlas v0.4.4 checks."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SCRIPTS = [
    "scripts/run_phase_grammar.py",
    "scripts/run_smoke_test.py",
    "scripts/reproduce_paper_figures.py",
    "scripts/run_blind_protocol.py",
    "scripts/run_baselines.py",
    "scripts/run_stress_tests.py",
    "scripts/run_holdout.py",
    "scripts/run_hybrid_demo.py",
    "scripts/generate_dataset_snapshot.py",
    "scripts/validate_artifact.py",
]
DEFAULT_TIMEOUT_SEC = 300


def make_env() -> dict[str, str]:
    env = os.environ.copy()
    for var in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
        env.setdefault(var, "1")
    env.setdefault("MPLCONFIGDIR", "/tmp/distinction-atlas-matplotlib")
    src = str(REPO / "src")
    env["PYTHONPATH"] = src + (os.pathsep + env["PYTHONPATH"] if env.get("PYTHONPATH") else "")
    return env


def run_script(script: str) -> dict[str, object]:
    print(f"\n$ {sys.executable} -u {script}", flush=True)
    started = time.time()
    try:
        completed = subprocess.run(
            [sys.executable, "-u", script],
            cwd=REPO,
            env=make_env(),
            timeout=DEFAULT_TIMEOUT_SEC,
            check=False,
        )
        return {
            "script": script,
            "returncode": int(completed.returncode),
            "elapsed_sec": round(time.time() - started, 3),
            "timeout_sec": DEFAULT_TIMEOUT_SEC,
        }
    except subprocess.TimeoutExpired as exc:
        # Child output is streamed directly, so there is usually no buffered output here.
        return {
            "script": script,
            "returncode": 124,
            "elapsed_sec": round(time.time() - started, 3),
            "timeout_sec": DEFAULT_TIMEOUT_SEC,
            "error": "timeout",
        }


def write_report(report: dict[str, object]) -> None:
    out = REPO / "outputs" / "run_all_report.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2), flush=True)


def main() -> int:
    started = time.time()
    steps: list[dict[str, object]] = []
    for script in SCRIPTS:
        step = run_script(script)
        steps.append(step)
        if step["returncode"] != 0:
            write_report({
                "benchmark": "DistinctionAtlas",
                "version": "0.4.4",
                "mode": "run_all",
                "status": "failed",
                "failed_script": script,
                "steps": steps,
            })
            return int(step["returncode"])
    write_report({
        "benchmark": "DistinctionAtlas",
        "version": "0.4.4",
        "mode": "run_all",
        "status": "passed",
        "elapsed_sec": round(time.time() - started, 3),
        "steps": steps,
    })
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
