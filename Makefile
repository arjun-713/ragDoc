.PHONY: test lint format typecheck check

PYTHON := $(shell if [ -x .venv/bin/python ]; then echo .venv/bin/python; else echo python; fi)

test:
	$(PYTHON) -m pytest --cov=ragdoctor

lint:
	$(PYTHON) -m ruff check .

format:
	$(PYTHON) -m ruff format .

typecheck:
	$(PYTHON) -m mypy ragdoctor

check: lint format typecheck test
