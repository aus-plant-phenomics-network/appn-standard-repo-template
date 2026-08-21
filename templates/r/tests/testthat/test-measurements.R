# §5: test files are tests/testthat/test-<topic>.R and test_that() descriptions
# read as sentences.

test_that("summarise_measurements returns one row per dataset", {
  # Arrange
  values <- c(1.5, 2.5, 3.0, 4.0)
  dataset_ids <- c("APN-000001", "APN-000001", "APN-000002", "APN-000002")

  # Act
  summary_table <- summarise_measurements(values, dataset_ids)

  # Assert
  expect_equal(nrow(summary_table), 2L)
  expect_named(
    summary_table,
    c("dataset_id", "measurement_count", "mean_value")
  )
})

test_that("summarise_measurements excludes NA from the mean but not the count", {
  # Arrange
  values <- c(2.0, NA, 4.0)
  dataset_ids <- rep("APN-000001", 3)

  # Act
  summary_table <- summarise_measurements(values, dataset_ids)

  # Assert — tolerance, never == on floats (§3.6).
  expect_equal(summary_table$measurement_count, 3L)
  expect_equal(summary_table$mean_value, 3.0, tolerance = 1e-8)
})

test_that("summarise_measurements rejects mismatched input lengths", {
  expect_error(
    summarise_measurements(values = c(1, 2), dataset_ids = "APN-000001"),
    regexp = "length"
  )
})

test_that("summarise_measurements returns NA for an all-missing dataset", {
  # Arrange — mean(NA, na.rm = TRUE) is NaN; assert the documented behaviour
  # rather than assuming it.
  values <- c(NA_real_, NA_real_)
  dataset_ids <- rep("APN-000009", 2)

  # Act
  summary_table <- summarise_measurements(values, dataset_ids)

  # Assert
  expect_true(is.nan(summary_table$mean_value) || is.na(summary_table$mean_value))
})

test_that("is_valid_reference_code accepts well-formed codes", {
  expect_true(is_valid_reference_code("APN-000123"))
  expect_true(all(is_valid_reference_code(c("APN-000123", "XYZ-999999"))))
})

test_that("is_valid_reference_code rejects malformed codes", {
  expect_false(is_valid_reference_code("apn-000123"))
  expect_false(is_valid_reference_code("APN-123"))
  expect_false(is_valid_reference_code(" APN-000123"))
})
