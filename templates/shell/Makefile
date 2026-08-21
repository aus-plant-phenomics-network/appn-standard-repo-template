.DEFAULT_GOAL := help
.PHONY: help install format format-check lint test check

SHELL_FILES := $(shell find scripts -type f -name '*.sh')

help:  ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) \
		| awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-12s\033[0m %s\n", $$1, $$2}'

install:  ## Install the toolchain (macOS/Homebrew; use apt or the release tarballs elsewhere)
	brew install shellcheck shfmt bats-core

format:  ## Format in place. Settings come from .editorconfig (§8).
	shfmt -w $(SHELL_FILES)

format-check:  ## Fail if formatting would change
	shfmt -d $(SHELL_FILES)

lint:  ## ShellCheck; any finding fails the build (§8)
	shellcheck $(SHELL_FILES)

test:  ## Run the bats suite
	bats tests/

check: format-check lint test  ## Everything CI runs. Run before opening a PR.
