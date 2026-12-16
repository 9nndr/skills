.PHONY: install test lint typecheck validate setup run clean

install:
	pip install -r requirements.txt -r requirements-dev.txt

test:
	pytest tests/ -v

lint:
	ruff check config/ tools/ scripts/ tests/

format:
	ruff format config/ tools/ scripts/ tests/

typecheck:
	mypy config/ tools/ scripts/

validate:
	python -m tools.schema_validator assets/sample-eda-artifact.json
	python -c "from config.skill_registry import get_registry; r=get_registry(); print('registry ok', len(r))"

setup:
	python -m scripts.setup

run:
	python -m scripts.run_eda assets/sample-datasets/mixed_customers.csv --out assets/sample-eda-artifact.json --validate --report assets/sample-eda-report.md

clean:
	rm -rf .pytest_cache .mypy_cache .ruff_cache assets/charts
	find . -type d -name __pycache__ -exec rm -rf {} +
