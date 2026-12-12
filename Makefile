# ALEA. Caches, llama.cpp and models live in /goinfre (the home folder is too small).
GOINFRE ?= /goinfre/$(USER)
export GOINFRE
export UV_CACHE_DIR ?= $(GOINFRE)/.cache/uv
export UV_PYTHON_INSTALL_DIR ?= $(GOINFRE)/.cache/uv-python
export MPLCONFIGDIR ?= $(GOINFRE)/.cache/matplotlib

.DEFAULT_GOAL := help
.PHONY: help install run lint format clean fclean

help: ## Show this list
	@grep -E '^[a-z]+:.*## ' $(MAKEFILE_LIST) | awk -F':.*## ' '{printf "  make %-8s %s\n", $$1, $$2}'

install: ## Python deps, .env from ~/env, llama.cpp and the 4B model (skips what is already there)
	uv sync
	@if [ ! -e .env ] && [ -f ~/env ]; then install -m 600 ~/env .env && echo ".env created from ~/env"; fi
	bash scripts/get_llama.sh
	bash scripts/get_model.sh

run: ## The tutor in the terminal (ARGS="--plain" for line mode, "--theme light")
	@uv run alea chat $(ARGS)

lint: ## Lint and format check (before every commit)
	uv run ruff check .
	uv run ruff format --check .

format: ## Fix lint and format
	uv run ruff check --fix .
	uv run ruff format .

clean: ## Remove caches (keeps runs/, .env, models)
	rm -rf .ruff_cache
	find . -name __pycache__ -type d -not -path './.venv/*' -prune -exec rm -rf {} +

fclean: clean ## Also remove .venv, llama.cpp and the models (make install restores them)
	rm -rf .venv $(GOINFRE)/llama.cpp $(GOINFRE)/models
