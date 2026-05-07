# Protocol Card: Blind Generation--Blind Recognition

## Input to generator

A mechanism name, trajectory length, split time, seed, and mechanism parameters.

## Output from generator

A time-indexed table with manifest channels `x`, `y`, hidden/audit channel `z`, tension channel `tension`, and evaluation-only latent fields `true_regime` and `split_active`.

## Input to observer

Only observable channels allowed by the observer's `feature_policy`, after query subsampling determined by `query_coverage`. The observer never receives `true_regime`.

## Recognition primitive

A deterministic two-cluster recognizer scans accessible one-dimensional projections and commits to the most separable candidate distinction. This intentionally models compression-limited recognition rather than a universal optimal detector.

## Scoring

After recognition, predictions are compared with latent labels in the post-commitment window. The protocol reports readability, ARI, split detection, false regime readout, hidden collapse, and misread regime.

## Interpretation

A high readability score means that a distinction survived the observer interface and was aligned with the generator-defined regime. A low readability score can mean either no split was detected or the observer committed to the wrong distinction; the error-mode fields disambiguate these cases.
