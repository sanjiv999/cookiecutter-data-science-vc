.PHONY: install lint format test clean show-help

install:
pip install -e .

lint:
ruff check src tests

format:
ruff format src tests

audit:
pip install safety && safety check -r requirements.txt

test:
pytest

clean:
rm -rf .pytest_cache reports/*.json reports/*.md

show-help:
@echo "Available targets: install lint format test audit clean"
