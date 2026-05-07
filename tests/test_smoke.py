from distinction_atlas.experiments import run_grid


def test_smoke_grid_has_expected_columns():
    df = run_grid(mechanisms=["null_stationary", "manifest_split"], seeds=range(2))
    assert df.shape[0] > 0
    for col in ["mechanism", "observer", "readability", "false_worldhood", "hidden_collapse", "misread_regime", "error_type"]:
        assert col in df.columns
    assert df["readability"].between(0, 1).all()
