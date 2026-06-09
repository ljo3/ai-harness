.PHONY: install eval agent

install:
	uv venv
	uv pip install -e .
	uv run playwright install chromium

eval:
	uv run python -m eval.main

agent:
	uv run python -m agent.main
