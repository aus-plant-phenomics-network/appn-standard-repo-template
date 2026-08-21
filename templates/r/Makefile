# Everything CI runs, runnable locally with one command (§3.11).
.DEFAULT_GOAL := help
.PHONY: help install document format lint test check clean

RSCRIPT ?= Rscript

help:  ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) \
		| awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-12s\033[0m %s\n", $$1, $$2}'

install:  ## Restore the renv library exactly as locked
	$(RSCRIPT) -e 'renv::restore(prompt = FALSE)'

document:  ## Regenerate NAMESPACE and man/ from roxygen comments
	$(RSCRIPT) -e 'devtools::document()'

format:  ## Format with styler (tidyverse style)
	$(RSCRIPT) -e 'styler::style_pkg(strict = TRUE)'

format-check:  ## Fail if styler would change anything
	$(RSCRIPT) -e ' \
	  changed <- styler::style_pkg(dry = "on")$$changed; \
	  if (any(changed)) { \
	    message("styler would reformat:\n  ", paste(names(changed)[changed], collapse = "\n  ")); \
	    quit(status = 1) \
	  }'

lint:  ## Lint with lintr; any lint fails the build (§3.11)
	$(RSCRIPT) -e 'lintr::lint_package()' -e 'if (length(lintr::lint_package())) quit(status = 1)'

test:  ## Run the testthat suite
	$(RSCRIPT) -e 'devtools::test(stop_on_failure = TRUE)'

coverage:  ## Report test coverage
	$(RSCRIPT) -e 'covr::report(covr::package_coverage(), file = "coverage.html")'

check: format-check lint test  ## Everything CI runs. Run before opening a PR.
	$(RSCRIPT) -e 'devtools::check(error_on = "warning")'

clean:  ## Remove build artefacts and caches
	rm -rf ..Rcheck *.tar.gz coverage.html styler/
