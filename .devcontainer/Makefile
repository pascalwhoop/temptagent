# Dev container targets (uses npx – no global install)
# Run from repo root: make -f .devcontainer/Makefile build
# Or: cd .devcontainer && make build
DEVCONTAINER_CLI := npx --yes @devcontainers/cli
WORKSPACE_FOLDER := $(shell cd "$(dir $(abspath $(lastword $(MAKEFILE_LIST))))" && cd .. && pwd)

.PHONY: build up down exec debug

.DEFAULT_GOAL := build

debug:
	@echo "Workspace: $(WORKSPACE_FOLDER)"
	@echo "Run: make -f .devcontainer/Makefile build (from repo root)"

build:
	$(DEVCONTAINER_CLI) build --workspace-folder $(WORKSPACE_FOLDER)

up:
	$(DEVCONTAINER_CLI) up --workspace-folder $(WORKSPACE_FOLDER)

down:
	$(DEVCONTAINER_CLI) down --workspace-folder $(WORKSPACE_FOLDER)

exec:
	@if [ -z "$(CMD)" ]; then \
		echo "Usage: make exec CMD='your command'"; \
		exit 1; \
	fi
	$(DEVCONTAINER_CLI) exec --workspace-folder $(WORKSPACE_FOLDER) -- $(CMD)
