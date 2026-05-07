.PHONY: smoke figures blind sweep snapshot test all

smoke:
	python -u scripts/run_smoke_test.py

figures:
	python -u scripts/reproduce_paper_figures.py

blind:
	python -u scripts/run_blind_protocol.py

sweep:
	python -u scripts/run_phase_sweep.py

snapshot:
	python -u scripts/generate_dataset_snapshot.py

test:
	python -m pytest tests

all: smoke figures blind sweep snapshot
