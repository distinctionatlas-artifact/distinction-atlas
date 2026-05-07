# Artifact Card: DistinctionAtlas v0.4.4

## Artifact type

Executable generative benchmark and synthetic dataset snapshot.

## Primary evaluation object

Observer-dependent regime readability: whether a generated latent distinction becomes recoverable under a specified observer ecology, feature interface, query coverage, and resource budget.

## Included components

- Controlled synthetic generators for null, manifest, hidden, edge-tension, compression-trap, and feedback-closure mechanisms.
- Observer families with different feature access policies and resource/query constraints.
- Blind generation--blind recognition protocol.
- Metrics for readability, ARI, false regime readout, hidden collapse, and misread regime.
- Scripts for smoke testing, full figure reproduction, phase sweeps, dataset snapshot generation, and artifact validation.
- Croissant-style metadata starter with Responsible AI fields for the synthetic snapshot.

## Non-goals

This artifact does not claim to simulate real-world regime formation. It operationalizes a narrower and testable problem: when do distinctions become stable, recoverable regimes under observer constraints?

## Reproducibility controls

- Deterministic seeds for generated trajectories.
- Deterministic two-cluster observer primitive.
- Human-readable JSON configs for mechanisms, observers, and protocol.
- Dockerfile and local Python quick start.

## Main expected qualitative results

1. Manifest splits are readable to manifest and audit observers.
2. Hidden splits are unreadable to manifest-only observers but rescued by audit access.
3. Null stationary trajectories can produce false regime readout under brittle low-resource projections.
4. Compression traps expose the difference between split detection and correct regime reading.
5. Error modes decompose into false regime readout, hidden collapse, and misread regime.

## Safety and Responsible AI notes

The dataset is synthetic and contains no personal or sensitive human-subject information. Risks arise mainly from overclaiming: the benchmark should be used to audit evaluation designs, not to draw direct conclusions about any real population or physical system.
