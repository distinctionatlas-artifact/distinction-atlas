# DistinctionAtlas artifact card

## Artifact type

Executable evaluation benchmark with synthetic generators, readout protocols, metrics, figures, and metadata starter files.

## Evaluation object

DistinctionAtlas evaluates **regime readability**: whether a persistent generative distinction remains recoverable under a specified observer ecology, query budget, feature interface, and resource/compression budget.

## What the benchmark is not

It is not a model leaderboard, not a claim that the synthetic mechanisms cover all real-world regimes, and not an attempt to infer metaphysical regime readability directly. The theoretical question is operationalized into measurable recognition protocols.

## Main artifact components

- Generators: six controlled latent mechanism families.
- Observers: six deterministic readout configurations with different feature access and budgets.
- Protocols: grid evaluation, blind generation--blind recognition, and resource-query phase sweep.
- Metrics: readability, ARI, false regime readout, hidden collapse, misaligned split, rescue rate, null rejection rate.
- Outputs: CSVs, JSON reports, and reproducible figures.

## Intended use

The artifact is intended for stress-testing claims about emergent or persistent regimes when observation is incomplete, resource-bounded, or feedback-mediated. It is especially useful for papers that need to distinguish between a true latent split, a hidden split, a collapsed split, and an observer-induced false split.

## Limitations

The current v0.4.4 suite is synthetic. This is a strength for causal control and a limitation for ecological validity. The paper should present real-data extension as future work, not as an already solved component.

## Responsible AI notes

The generated dataset contains no personal data, no human-subject records, no scraped data, and no sensitive attributes. The main risk is overinterpretation: users may treat synthetic regimes as evidence that any real-world system has the same structure. Documentation should emphasize that DistinctionAtlas evaluates interface-dependent readability, not real-world truth by itself.
