#' Summarise measurement values by dataset
#'
#' Groups measurement values by their dataset identifier and returns per-dataset
#' counts and means. `NA` values are excluded from the mean but still counted,
#' because a dataset with many missing readings is a data-quality signal worth
#' seeing rather than hiding.
#'
#' @param values Numeric vector of recorded measurement values.
#' @param dataset_ids Character vector of dataset identifiers, same length as
#'   `values`.
#' @return A tibble with columns `dataset_id`, `measurement_count` and
#'   `mean_value`, one row per distinct dataset.
#' @examples
#' summarise_measurements(
#'   values = c(1.5, 2.5, NA, 4.0),
#'   dataset_ids = c("APN-000001", "APN-000001", "APN-000002", "APN-000002")
#' )
#' @export
summarise_measurements <- function(values, dataset_ids) {
  stopifnot(
    is.numeric(values),
    is.character(dataset_ids),
    length(values) == length(dataset_ids)
  )

  tibble::tibble(
    dataset_id = dataset_ids,
    value = values
  ) |>
    dplyr::group_by(.data$dataset_id) |>
    dplyr::summarise(
      measurement_count = dplyr::n(),
      mean_value = mean(.data$value, na.rm = TRUE),
      .groups = "drop"
    )
}

#' Test whether a string is a valid APPN reference code
#'
#' Predicate functions are `is_`/`has_` prefixed and return a length-one
#' logical (§5).
#'
#' @param value Character vector of candidate reference codes.
#' @return Logical vector the same length as `value`.
#' @examples
#' is_valid_reference_code(c("APN-000123", "apn-1"))
#' @export
is_valid_reference_code <- function(value) {
  stopifnot(is.character(value))

  grepl("^[A-Z]{3}-[0-9]{6}$", value)
}
