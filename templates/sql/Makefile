.DEFAULT_GOAL := help
.PHONY: help install format format-check lint test check

SQL_PATHS ?= models migrations

help:  ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) \
		| awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-12s\033[0m %s\n", $$1, $$2}'

install:  ## Install SQLFluff (and dbt, if used)
	pip install "sqlfluff>=3.3" "sqlfluff-templater-dbt>=3.3"

format:  ## Auto-fix what SQLFluff can fix safely
	sqlfluff fix $(SQL_PATHS)

format-check:  ## Fail if formatting would change
	sqlfluff lint $(SQL_PATHS) --rules layout,capitalisation

lint:  ## Full lint
	sqlfluff lint $(SQL_PATHS)

test:  ## Run the model assertions (uniqueness, not-null, relationships)
	dbt build --select state:modified+ || dbt build

check: lint test  ## Everything CI runs. Run before opening a PR.
