#!/usr/bin/env bash
#
# Scaffold a new APPN repository from templates/.
# Usage: new-repo.sh [--apply] <language> <target-dir> [repo-name]
#
# Copies templates/shared/ then overlays templates/<language>/, concatenating
# the two .gitignore files rather than letting the overlay clobber the shared
# one. Defaults to a dry run (§8).

set -euo pipefail
IFS=$'\n\t'

readonly LOG_PREFIX="[new-repo]"
readonly EXIT_USAGE=2
readonly REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
readonly TEMPLATE_DIR="${REPO_ROOT}/templates"

apply=false

usage() {
    cat <<'USAGE'
Scaffold a new APPN repository from the templates in this repository.

Usage:
  new-repo.sh [options] <language> <target-dir> [repo-name]

Arguments:
  language      python | typescript | r | sql | shell | none
                "none" copies only the shared, language-agnostic files.
  target-dir    Where to create the repository. Must not already exist,
                or must be empty.
  repo-name     Used to replace {{REPO_NAME}} placeholders.
                Defaults to the basename of target-dir.

Options:
  --apply       Actually write files. Without this, nothing is created.
  --dry-run     List what would be copied and exit (default).
  -h, --help    Show this message.

Examples:
  new-repo.sh python /tmp/appn-ingest --dry-run
  new-repo.sh --apply typescript ~/code/appn-data-portal
USAGE
}

log() {
    printf '%s %s\n' "${LOG_PREFIX}" "$*" >&2
}

die() {
    log "ERROR: $*"
    exit 1
}

parse_arguments() {
    while [[ $# -gt 0 ]]; do
        case "$1" in
            --apply)
                apply=true
                shift
                ;;
            --dry-run)
                apply=false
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

    if [[ $# -lt 2 || $# -gt 3 ]]; then
        usage >&2
        exit "${EXIT_USAGE}"
    fi

    language="$1"
    target_dir="$2"
    repo_name="${3:-$(basename "${target_dir}")}"

    case "${language}" in
        python | typescript | r | sql | shell | none) ;;
        *) die "unknown language: ${language} (expected python, typescript, r, sql, shell or none)" ;;
    esac

    [[ -d "${TEMPLATE_DIR}/shared" ]] || die "templates/shared not found under ${REPO_ROOT}"
    if [[ "${language}" != none ]]; then
        [[ -d "${TEMPLATE_DIR}/${language}" ]] || die "templates/${language} not found"
    fi

    if [[ -e "${target_dir}" ]]; then
        [[ -d "${target_dir}" ]] || die "target exists and is not a directory: ${target_dir}"
        # Refuse to scaffold over existing work.
        if [[ -n "$(ls -A "${target_dir}" 2>/dev/null)" ]]; then
            die "target directory is not empty: ${target_dir}"
        fi
    fi
}

copy_tree() {
    local source_dir="$1"
    local destination_dir="$2"

    # -a preserves the executable bit on scripts; the trailing /. copies dotfiles.
    if [[ "${apply}" == true ]]; then
        cp -a "${source_dir}/." "${destination_dir}/"
    else
        while IFS= read -r -d '' path; do
            printf '  %s\n' "${path#"${source_dir}/"}"
        done < <(find "${source_dir}" -type f -print0 | sort -z)
    fi
}

merge_gitignore() {
    local shared_ignore="${TEMPLATE_DIR}/shared/.gitignore"
    local language_ignore="${TEMPLATE_DIR}/${language}/.gitignore"

    [[ -f "${language_ignore}" ]] || return 0
    [[ "${apply}" == true ]] || return 0

    {
        cat "${shared_ignore}"
        printf '\n'
        cat "${language_ignore}"
    } > "${target_dir}/.gitignore"
}

substitute_placeholders() {
    [[ "${apply}" == true ]] || return 0

    local file
    local substituted=0

    # find -print0 rather than `grep -rlZ`: BSD grep does not emit NUL
    # separators for -Z, so the read loop silently sees nothing on macOS.
    while IFS= read -r -d '' file; do
        grep -qF '{{REPO_NAME}}' "${file}" || continue
        # sed -i needs an empty argument on BSD/macOS and must not have one on GNU.
        if sed --version >/dev/null 2>&1; then
            sed -i "s/{{REPO_NAME}}/${repo_name}/g" "${file}"
        else
            sed -i '' "s/{{REPO_NAME}}/${repo_name}/g" "${file}"
        fi
        substituted=$((substituted + 1))
    done < <(find "${target_dir}" -type f -print0)

    log "Set {{REPO_NAME}} to '${repo_name}' in ${substituted} file(s)"
}

report_remaining_placeholders() {
    [[ "${apply}" == true ]] || return 0

    local count
    count="$(grep -rlF '{{' "${target_dir}" 2>/dev/null | wc -l | tr -d ' ')"
    if [[ "${count}" -gt 0 ]]; then
        log "${count} file(s) still contain {{PLACEHOLDER}} markers."
        log "(dbt jinja such as {{ ref() }} in .sql models is a false positive.)"
        log "Find them with:"
        log "  grep -rnF '{{' ${target_dir}"
    fi
}

main() {
    local language target_dir repo_name

    parse_arguments "$@"

    if [[ "${apply}" == true ]]; then
        mkdir -p "${target_dir}"
    else
        log "DRY RUN: nothing will be written. Re-run with --apply."
    fi

    log "Shared files -> ${target_dir}"
    copy_tree "${TEMPLATE_DIR}/shared" "${target_dir}"

    if [[ "${language}" != none ]]; then
        log "Language overlay (${language}) -> ${target_dir}"
        copy_tree "${TEMPLATE_DIR}/${language}" "${target_dir}"
        merge_gitignore
    fi

    substitute_placeholders
    report_remaining_placeholders

    if [[ "${apply}" != true ]]; then
        return 0
    fi

    # TEMPLATE-NOTES.md documents the template, not the new repository.
    rm -f "${target_dir}/TEMPLATE-NOTES.md"

    # A language overlay that ships a real, loaded config/config.yaml replaces
    # the shared illustrative example, so the new repository has one config file.
    if [[ -f "${target_dir}/config/config.yaml" ]]; then
        rm -f "${target_dir}/config/config.example.yaml"
    fi

    log "Done. Next:"
    log "  1. cd ${target_dir} && git init && git branch -M main"
    log "  2. cp licenses/<your-licence> LICENSE && rm -r licenses"
    log "  3. Fill in README.md, CITATION.cff and .github/CODEOWNERS"
    log "  4. Enable the right ecosystem in .github/dependabot.yml"
    log "  5. Run the project's 'make check' (or 'npm run check') before the first commit"

    case "${language}" in
        python | typescript)
            log "  6. Configure: edit config/config.yaml (no secrets), then for secrets:"
            log "       cp .env.example .env   # set APPN_EXAMPLE__UPSTREAM__API_TOKEN"
            log "       set -a && source .env && set +a"
            ;;
    esac
    if [[ "${language}" != none ]]; then
        log "Remaining decisions (rename, what to delete): ${TEMPLATE_DIR}/${language}/TEMPLATE-NOTES.md"
    fi
}

main "$@"
