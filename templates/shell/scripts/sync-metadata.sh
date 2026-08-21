#!/usr/bin/env bash
#
# Sync generated output files to object storage.
# Usage: sync-metadata.sh [--dry-run] <source-dir> <remote-target>
#
# Exits non-zero on any failure. Logs to stderr so stdout stays pipeable (§8).

set -euo pipefail
IFS=$'\n\t'

readonly LOG_PREFIX="[sync-metadata]"
readonly EXIT_USAGE=2

# Destructive operations default to --dry-run and require an explicit flag to
# actually run (§8).
dry_run=true

usage() {
    cat <<'USAGE'
Sync generated output files to object storage.

Usage:
  sync-metadata.sh [options] <source-dir> <remote-target>

Arguments:
  source-dir      Directory of generated files to upload. Must exist.
  remote-target   rclone remote and path, e.g. appn-store:metadata/2026

Options:
  --apply         Actually perform the sync. Without this, nothing is written.
  --dry-run       Show what would be synced and exit (default).
  -h, --help      Show this message.

Environment:
  RCLONE_CONFIG   Path to the rclone config. Credentials come from the
                  environment or a secrets manager, never from this script.
USAGE
}

log() {
    printf '%s %s %s\n' "${LOG_PREFIX}" "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$*" >&2
}

die() {
    log "ERROR: $*"
    exit 1
}

require_command() {
    local command_name="$1"
    if ! command -v "${command_name}" >/dev/null 2>&1; then
        die "required command not found: ${command_name}"
    fi
}

parse_arguments() {
    while [[ $# -gt 0 ]]; do
        case "$1" in
            --apply)
                dry_run=false
                shift
                ;;
            --dry-run)
                dry_run=true
                shift
                ;;
            -h | --help)
                usage
                exit 0
                ;;
            -*)
                usage >&2
                die "unknown option: $1"
                ;;
            *)
                break
                ;;
        esac
    done

    if [[ $# -ne 2 ]]; then
        usage >&2
        exit "${EXIT_USAGE}"
    fi

    # Validate every argument before doing any work (§8).
    source_dir="$1"
    remote_target="$2"

    [[ -d "${source_dir}" ]] || die "source directory does not exist: ${source_dir}"
    [[ -n "${remote_target}" ]] || die "remote target must not be empty"
}

count_files() {
    local directory="$1"
    local count=0
    # Never parse ls; use find -print0 with read -d '' (§8).
    while IFS= read -r -d '' _; do
        count=$((count + 1))
    done < <(find "${directory}" -type f -print0)
    printf '%d\n' "${count}"
}

main() {
    local source_dir remote_target

    parse_arguments "$@"
    require_command rclone
    require_command find

    local file_count
    file_count="$(count_files "${source_dir}")"
    log "Found ${file_count} file(s) under ${source_dir}"

    if [[ "${file_count}" -eq 0 ]]; then
        log "Nothing to sync"
        return 0
    fi

    if [[ "${dry_run}" == true ]]; then
        log "DRY RUN: would sync ${source_dir} -> ${remote_target}"
        rclone sync "${source_dir}" "${remote_target}" --checksum --dry-run
        log "Dry run complete. Re-run with --apply to sync."
        return 0
    fi

    log "Syncing ${source_dir} -> ${remote_target}"
    rclone sync "${source_dir}" "${remote_target}" --checksum
    log "Sync complete"
}

main "$@"
