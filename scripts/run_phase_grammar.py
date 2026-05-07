#!/usr/bin/env python
"""Run the DistinctionAtlas v0.4 phase-grammar diagnostics."""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

for _var in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_var, "1")
os.environ.setdefault("MPLCONFIGDIR", "/tmp/distinction-atlas-matplotlib")

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))

import pandas as pd

from distinction_atlas.phase_grammar import (
    interface_sweep,
    make_regime_table,
    phase_outcome_summary,
    plot_archetypal_split_grammar,
    plot_interface_phase_map,
    plot_latent_split_diagnostic,
    plot_observer_phase_outcomes,
    plot_regime_overview,
)


def main() -> None:
    out = REPO / "outputs" / "phase_grammar"
    out.mkdir(parents=True, exist_ok=True)

    regime = make_regime_table(seeds=range(12))
    regime.to_csv(out / "phase_regime_table.csv", index=False)

    sweep = interface_sweep(seeds=range(24))
    sweep.to_csv(out / "interface_sweep.csv", index=False)

    plot_archetypal_split_grammar(out / "fig_1_archetypal_split_grammar.png")
    plot_interface_phase_map(sweep, out / "fig_2_interface_phase_map.png")
    plot_regime_overview(out / "fig_3_regime_overview.png")
    plot_latent_split_diagnostic(out / "fig_appendix_latent_split_diagnostic.png")

    blind_path = REPO / "outputs" / "blind_protocol" / "blind_results.csv"
    observer_summary_rows = 0
    if blind_path.exists():
        blind = pd.read_csv(blind_path)
        obs_summary = phase_outcome_summary(blind)
        obs_summary.to_csv(out / "observer_phase_outcome_summary.csv", index=False)
        plot_observer_phase_outcomes(obs_summary, out / "fig_4_observer_phase_outcomes.png")
        observer_summary_rows = int(obs_summary.shape[0])

    report = {
        "version": "0.4.4",
        "phase_regime_rows": int(regime.shape[0]),
        "interface_sweep_rows": int(sweep.shape[0]),
        "observer_phase_outcome_rows": observer_summary_rows,
        "figures": [
            "fig_1_archetypal_split_grammar.png",
            "fig_2_interface_phase_map.png",
            "fig_3_regime_overview.png",
            "fig_4_observer_phase_outcomes.png" if observer_summary_rows else None,
            "fig_appendix_latent_split_diagnostic.png",
        ],
    }
    (out / "phase_grammar_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
    sys.stdout.flush()
    sys.stderr.flush()
    # In some constrained reviewer/container environments matplotlib/pandas
    # shutdown hooks can stall after all files have already been written.
    # The phase-grammar script is a terminal entry point, so a clean process
    # exit after flushing is safer than relying on interpreter shutdown.
    os._exit(0)
