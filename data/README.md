# Data

This directory contains a generated synthetic snapshot and Croissant-style metadata starter.

```text
generated/distinction_atlas_synthetic_v0_3.csv
metadata/croissant.json
```

The CSV is produced by:

```bash
python scripts/generate_dataset_snapshot.py
```

Each row is one time point in a generated trajectory. Columns include:

- `t`: time index.
- `true_regime`: latent regime label used only for evaluation.
- `split_active`: post-commitment evaluation indicator.
- `x`, `y`: manifest observable channels.
- `z`: hidden/audit channel.
- `tension`: edge or pre-commitment channel.
- `mechanism`: generator family.
- `seed`: generator seed.
- `run_id`: mechanism-seed identifier.

The dataset is synthetic and contains no personal or sensitive human-subject information. The primary contribution is the executable benchmark/codebase. If the static snapshot is treated as a dataset contribution, replace placeholder URLs in `metadata/croissant.json` with the final hosted dataset page and run the official Croissant validator.
