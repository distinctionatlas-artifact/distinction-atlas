#!/usr/bin/env python3
"""Generate a static CSV snapshot for hosting or Croissant documentation."""

from __future__ import annotations

import os

# Keep tiny SVD/linear-algebra calls from spawning many BLAS threads in
# reviewer containers. This avoids slowdowns/OOM in phase-sweep runs.
for _var in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_var, "1")
os.environ.setdefault("MPLCONFIGDIR", "/tmp/distinction-atlas-matplotlib")

import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))

from distinction_atlas.generators import MECHANISMS, generate_suite
from distinction_atlas.io import write_csv


def main() -> None:
    df = generate_suite(mechanisms=MECHANISMS, seeds=range(20))
    path = write_csv(REPO / "data" / "generated" / "distinction_atlas_synthetic_v0_3.csv", df)
    print(f"wrote {path} rows={df.shape[0]}")


if __name__ == "__main__":
    main()
