#!/usr/bin/env python3
"""Run DistinctionAtlas blind generation--blind recognition protocol."""

from __future__ import annotations

import os

# Keep tiny SVD/linear-algebra calls from spawning many BLAS threads in
# reviewer containers. This avoids slowdowns/OOM in phase-sweep runs.
for _var in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_var, "1")
os.environ.setdefault("MPLCONFIGDIR", "/tmp/distinction-atlas-matplotlib")

import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))


def rel(path: str | Path) -> str:
    return str(Path(path).resolve().relative_to(REPO.resolve()))


from distinction_atlas.io import write_csv, write_json
from distinction_atlas.plotting import plot_blind_protocol_summary, plot_readability_phase
from distinction_atlas.protocols import (
    BlindProtocolConfig,
    ecology_gain,
    make_blind_challenges,
    run_blind_recognition,
    summarize_blind_protocol,
)


def main() -> None:
    out_dir = REPO / "outputs" / "blind_protocol"
    cfg = BlindProtocolConfig()
    observed, private, full = make_blind_challenges(cfg)
    print(f"constructed {private.shape[0]} blind challenges", flush=True)
    results = run_blind_recognition(full, progress_every=8)
    print(f"scored {results.shape[0]} observer-challenge rows", flush=True)
    summary = summarize_blind_protocol(results)

    write_csv(out_dir / "challenge_table_observed.csv", observed)
    write_csv(out_dir / "challenge_labels_private_for_scoring.csv", private)
    write_csv(out_dir / "blind_results.csv", results)
    write_csv(out_dir / "blind_summary.csv", summary)
    fig3 = plot_blind_protocol_summary(summary, out_dir / "fig_3_blind_protocol_summary.png")
    fig4 = plot_readability_phase(results, out_dir / "fig_4_blind_readability_phase.png")

    payload = {
        "benchmark": "DistinctionAtlas",
        "mode": "blind_generation_blind_recognition",
        "n_challenges": int(private.shape[0]),
        "n_rows_observed": int(observed.shape[0]),
        "n_result_rows": int(results.shape[0]),
        "mechanisms": list(cfg.mechanisms),
        "seeds": list(cfg.seeds),
        "shuffle_seed": int(cfg.shuffle_seed),
        "mean_readability": float(results["readability"].mean()),
        "ecology_gain_full_over_manifest_high": ecology_gain(results),
        "outputs": {
            "observed_challenge_table": rel(out_dir / "challenge_table_observed.csv"),
            "private_labels_for_scoring": rel(out_dir / "challenge_labels_private_for_scoring.csv"),
            "results_csv": rel(out_dir / "blind_results.csv"),
            "summary_csv": rel(out_dir / "blind_summary.csv"),
            "fig_3": rel(fig3),
            "fig_4": rel(fig4),
        },
    }
    write_json(out_dir / "blind_protocol_report.json", payload)
    print(json.dumps(payload, indent=2))


if __name__ == "__main__":
    main()
