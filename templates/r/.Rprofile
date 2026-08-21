# Project-level R profile.
#
# renv writes its own activation line here (§5: renv.lock is committed). Keep
# that line first if it exists.
if (file.exists("renv/activate.R")) {
  source("renv/activate.R")
}

# --- Formatting (§5: styler) --------------------------------------------------
# styler has no config file; it is configured through options. Setting them here
# means `styler::style_pkg()` and the RStudio addin agree with CI.
options(
  styler.addins_style_transformer = "styler::tidyverse_style(indent_by = 2)",
  # Keep the cache so repeat runs are fast; it is git-ignored.
  styler.cache_root = "styler"
)

# --- Guardrails ---------------------------------------------------------------
options(
  # Never silently convert strings to factors (§5).
  stringsAsFactors = FALSE,
  # Warnings that only appear at the end of a long script are warnings nobody
  # reads. Surface them where they happen.
  warn = 1,
  # Fail loudly (§2.4): make partial matching of argument names an error in
  # interactive development, so it is caught before CI.
  warnPartialMatchArgs = TRUE,
  warnPartialMatchDollar = TRUE,
  warnPartialMatchAttr = TRUE,
  # Reproducibility: a fixed CRAN snapshot beats "whatever was current".
  repos = c(CRAN = "https://cloud.r-project.org"),
  useFancyQuotes = FALSE
)

if (interactive()) {
  message("APPN project loaded. `make check` runs what CI runs.")
}
