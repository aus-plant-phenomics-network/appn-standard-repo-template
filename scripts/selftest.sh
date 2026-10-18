#!/usr/bin/env bash
#
# Scaffold a repository from the templates and run its own checks against it,
# exactly as a new project would on its first commit.
# Usage: selftest.sh <python|typescript> [work-dir]
#
# CI runs this on every change to templates/ or scripts/, so a template that
# would hand a broken repository to its first user fails here instead.

set -euo pipefail
IFS=$'\n\t'

readonly LOG_PREFIX="[selftest]"
readonly EXIT_USAGE=2
readonly REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

log() {
    printf '%s %s\n' "${LOG_PREFIX}" "$*" >&2
}

die() {
    log "ERROR: $*"
    exit 1
}

usage() {
    printf 'Usage: %s <python|typescript> [work-dir]\n' "$(basename "$0")" >&2
}

check_python() {
    local repo="$1"

    log "Creating virtualenv"
    "${PYTHON:-python3}" -m venv "${repo}/.venv"
    # shellcheck disable=SC1091 # created just above
    source "${repo}/.venv/bin/activate"
    pip install --quiet --upgrade pip
    pip install --quiet -e "${repo}[dev]"

    log "make check"
    make -C "${repo}" check
    log "make test-integration"
    make -C "${repo}" test-integration
}

check_typescript() {
    local repo="$1"

    log "npm ci"
    (cd "${repo}" && npm ci --no-audit --no-fund)
    log "npm run check"
    (cd "${repo}" && npm run check)
    log "npm run test:integration"
    (cd "${repo}" && npm run test:integration)
    log "npm run build"
    (cd "${repo}" && npm run build)
}

main() {
    if [[ $# -lt 1 || $# -gt 2 ]]; then
        usage
        exit "${EXIT_USAGE}"
    fi

    local language="$1"
    local work_dir="${2:-$(mktemp -d)}"
    local repo="${work_dir}/appn-selftest-${language}"

    case "${language}" in
        python | typescript) ;;
        *) die "no self-test for language: ${language}" ;;
    esac

    [[ ! -e "${repo}" ]] || die "already exists: ${repo}"

    log "Scaffolding ${language} into ${repo}"
    "${REPO_ROOT}/scripts/new-repo.sh" --apply "${language}" "${repo}" appn-selftest

    "check_${language}" "${repo}"
    log "OK: ${language} template passes its own checks"
}

main "$@"
