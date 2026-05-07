from distinction_atlas.phase_grammar import make_regime_table


def test_phase_grammar_expected_labels():
    table = make_regime_table(seeds=range(2))
    expected = {
        "Q0_same": "same-regime",
        "Q1_surface_only": "surface-only",
        "Q2_latent": "latent-split",
        "Q3_manifest": "manifest-split",
    }
    for scenario, label in expected.items():
        observed = set(table.loc[table["scenario"] == scenario, "phase_label"])
        assert label in observed
