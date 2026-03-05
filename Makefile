.PHONY: setup demo test lint clean

PYTHON ?= python3
PYTHONPATH := src

setup:
	@$(PYTHON) -m venv .venv
	@mkdir -p artifacts
	@echo "OK: environment ready"

demo:
	@mkdir -p artifacts
	@PYTHONPATH="$(PYTHONPATH)" $(PYTHON) -m portfolio_proof report --examples examples --out artifacts/report.md
	@echo "OK: wrote artifacts/report.md"

test:
	@PYTHONPATH="$(PYTHONPATH)" $(PYTHON) -m unittest discover -s tests -p "test_*.py" -q

lint:
	@PYTHONPATH="$(PYTHONPATH)" $(PYTHON) -m portfolio_proof lint

clean:
	@rm -rf artifacts .venv
	@echo "OK: cleaned"
