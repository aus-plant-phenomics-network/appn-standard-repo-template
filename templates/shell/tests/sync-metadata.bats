#!/usr/bin/env bats
#
# §8: bats-core for anything with non-trivial logic.
#
#   brew install bats-core        # or: npm i -g bats
#   bats tests/

setup() {
    SCRIPT="${BATS_TEST_DIRNAME}/../scripts/sync-metadata.sh"
    SOURCE_DIR="${BATS_TEST_TMPDIR}/source"
    mkdir -p "${SOURCE_DIR}"

    # Stub rclone so tests never touch the network (§3.6).
    STUB_BIN="${BATS_TEST_TMPDIR}/bin"
    mkdir -p "${STUB_BIN}"
    cat > "${STUB_BIN}/rclone" <<'STUB'
#!/usr/bin/env bash
echo "rclone $*"
STUB
    chmod +x "${STUB_BIN}/rclone"
    PATH="${STUB_BIN}:${PATH}"
    export PATH
}

@test "prints usage and exits 2 when no arguments are given" {
    run "${SCRIPT}"
    [ "${status}" -eq 2 ]
    [[ "${output}" == *"Usage:"* ]]
}

@test "prints usage and exits 0 for --help" {
    run "${SCRIPT}" --help
    [ "${status}" -eq 0 ]
    [[ "${output}" == *"Sync generated output files"* ]]
}

@test "fails when the source directory does not exist" {
    run "${SCRIPT}" "${BATS_TEST_TMPDIR}/missing" remote:path
    [ "${status}" -eq 1 ]
    [[ "${output}" == *"source directory does not exist"* ]]
}

@test "rejects an unknown option" {
    run "${SCRIPT}" --frobnicate "${SOURCE_DIR}" remote:path
    [ "${status}" -eq 1 ]
    [[ "${output}" == *"unknown option"* ]]
}

@test "returns early and syncs nothing when the source directory is empty" {
    run "${SCRIPT}" --apply "${SOURCE_DIR}" remote:path
    [ "${status}" -eq 0 ]
    [[ "${output}" == *"Nothing to sync"* ]]
    [[ "${output}" != *"rclone sync"* ]]
}

@test "defaults to a dry run that does not write" {
    touch "${SOURCE_DIR}/measurement.json"

    run "${SCRIPT}" "${SOURCE_DIR}" remote:path
    [ "${status}" -eq 0 ]
    [[ "${output}" == *"DRY RUN"* ]]
    [[ "${output}" == *"--dry-run"* ]]
}

@test "syncs for real only when --apply is given" {
    touch "${SOURCE_DIR}/measurement.json"

    run "${SCRIPT}" --apply "${SOURCE_DIR}" remote:path
    [ "${status}" -eq 0 ]
    [[ "${output}" == *"rclone sync"* ]]
    [[ "${output}" != *"--dry-run"* ]]
}

@test "counts files with spaces in their names" {
    touch "${SOURCE_DIR}/a file with spaces.json"

    run "${SCRIPT}" "${SOURCE_DIR}" remote:path
    [ "${status}" -eq 0 ]
    [[ "${output}" == *"Found 1 file(s)"* ]]
}
