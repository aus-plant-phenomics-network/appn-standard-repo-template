# APPN Coding Standards

**Australian Plant Phenomics Network - Software Engineering Guide**

| | |
|---|---|
| **Version** | 1.0 (draft) |
| **Status** | For review |
| **Applies to** | All code written for, or contributed to, APPN systems and repositories |
| **Platform** | GitHub - repositories, Actions, Dependabot, code scanning and Releases |
| **Review cycle** | Annually, or when a major toolchain change lands |

---

## 1. Purpose and scope

This guide defines how code is written, reviewed, documented and released across APPN. It exists so that:

- **Research outputs are reproducible.** Code that produces or transforms data is part of the scientific record.
- **Systems survive staff turnover.** Node staff, students and contractors rotate; the code stays.
- **Contributions across nodes are consistent.** A researcher at one node should be able to read, run and extend code written at another.
- **Infrastructure is auditable.** Data portals, identifier services and repositories carry obligations around persistence and provenance.

**Scope.** These standards apply to analysis scripts, pipelines, web applications, APIs, infrastructure-as-code and configuration held in APPN repositories or deployed on APPN infrastructure.

**Out of scope.** Exploratory notebooks kept in a personal workspace, one-off scratch code that is never committed, and third-party software APPN merely deploys.

**Normative language.** *Must* = required; a reviewer should block a merge on it. *Should* = strongly recommended; deviation needs a stated reason. *May* = optional.

---

## 2. Guiding principles

1. **Optimise for the reader.** Code is read far more often than written. Clarity beats cleverness every time.
2. **Reproducible by default.** Anyone with the repository, a lockfile and documented inputs should get the same outputs.
3. **Make state explicit.** No hidden working directories, no reliance on "whatever was in the environment". Inputs and outputs are declared.
4. **Fail loudly and early.** Silent failure in a data pipeline is worse than a crash - it produces plausible, wrong numbers.
5. **Automate the boring rules.** Formatting and lint rules are enforced by tooling, not by humans in review. Reviewers spend their attention on logic, correctness and design.
6. **Small, reviewable changes.** A pull request that one person can hold in their head gets a better review than one that cannot.
7. **FAIR applies to code, not just data.** Code that generates published results must be findable, citable and openly licensed wherever possible.

---

## 3. Universal standards

These apply regardless of language.

### 3.1 Repository structure

Every repository must contain:

| File | Purpose |
|---|---|
| `README.md` | What it is, who owns it, how to install, how to run, how to test |
| `LICENSE` | See §3.9 |
| `CONTRIBUTING.md` | Branching, review and local setup expectations (may link to this guide) |
| `CHANGELOG.md` | Human-readable change history for anything versioned or deployed |
| `.gitignore` | Language-appropriate; must exclude credentials, data and build artefacts |
| `CITATION.cff` | Required for any repository producing published research outputs |

A recommended layout:

```
repo-name/
├── README.md
├── LICENSE
├── CHANGELOG.md
├── CITATION.cff
├── pyproject.toml          # or equivalent manifest
├── src/<package>/          # library / application code
├── scripts/                # entry points, CLI wrappers, ops scripts
├── tests/                  # mirrors src/ structure
├── config/                 # example configs; NEVER real secrets
├── docs/                   # architecture notes, ADRs, runbooks
└── .github/
    ├── CODEOWNERS
    ├── dependabot.yml
    ├── pull_request_template.md
    ├── ISSUE_TEMPLATE/
    │   ├── bug_report.yml
    │   └── feature_request.yml
    └── workflows/
        ├── ci.yml
        ├── codeql.yml
        └── release.yml
```

**Naming.** Repositories use lowercase `kebab-case` (`appn-data-portal`, not `APPN_DataPortal`). Repository names should say what the thing is, not who wrote it.

**GitHub repository settings.** Every APPN repository:

- Lives in the APPN GitHub organisation, not a personal account. Code written on APPN time under a personal account is a continuity risk - transfer it.
- Has a description, meaningful topics (`data-pipeline`, `research-infrastructure`, `appn`) and, where public, a link to the deployed service or documentation.
- Has a `CODEOWNERS` file so review requests route automatically.
- Disables merge commits *or* squash merges - pick one merge strategy per repository and enforce it in settings so history stays consistent. Squash-merge is the default recommendation for feature branches.
- Enables "automatically delete head branches" after merge.
- Uses GitHub Issues (or a linked project board) for work tracking, so commits and PRs can reference issue numbers.
- Is **archived**, not deleted, when retired - with a README banner stating the status, replacement (if any) and date.

### 3.2 README requirements

A README must answer, in this order:

1. **What is this and why does it exist?** Two to four sentences, no jargon.
2. **Status.** Active / maintenance-only / archived. Include the maintaining node and a contact role (not a personal email that will go stale).
3. **Install.** Exact commands, including the required runtime version.
4. **Run.** The minimal command that does something useful, with sample input.
5. **Configure.** Every environment variable and config key, with defaults and whether it is required.
6. **Test.** How to run the test suite.
7. **Deploy.** Or a link to the runbook.
8. **Licence and citation.**

If a new starter cannot get the project running from the README alone in under thirty minutes, the README is incomplete.

### 3.3 Version control

**Branching.** Trunk-based development with short-lived branches:

- `main` is always deployable. Direct pushes are disabled via a GitHub branch protection rule / ruleset.
- Work happens on `feature/<short-description>`, `fix/<short-description>`, or `chore/<short-description>`.
- Branches live days, not weeks. Long-lived branches accumulate merge pain and hide work from review.
- Release branches (`release/1.4.x`) only where a version must be supported after `main` has moved on.

**Required branch protection on `main`:**

| Setting | Value |
|---|---|
| Require a pull request before merging | Yes |
| Required approvals | 1 (2 for auth, identifiers, persistence or production data) |
| Dismiss stale approvals on new commits | Yes |
| Require review from Code Owners | Yes |
| Require status checks to pass | Optional - CI, lint, type check, security scan |
| Require branches to be up to date before merging | Yes |
| Require conversation resolution before merging | Yes |
| Require signed commits | Yes, where the team has signing set up |
| Require linear history | Yes |
| Allow force pushes / deletions | No - including for administrators |

Protection rules apply to administrators. "I'll just push this one directly" is how untested code reaches production.

**Commits.** Use [Conventional Commits](https://www.conventionalcommits.org/):

```
<type>(<optional scope>): <imperative summary, ≤72 chars>

<body: why the change was made, not what changed - the diff shows what>

Refs: #1234
```

Reference GitHub issues by number in the commit body or PR description. Use closing keywords (`Closes #1234`, `Fixes #1234`) in the **PR description** so the issue closes on merge - not in individual commit messages, where a squash merge can close issues unexpectedly.

Types: `feat`, `fix`, `docs`, `refactor`, `test`, `chore`, `perf`, `build`, `ci`.

```
feat(ingest): follow pagination tokens on the records API

The upstream API returns paginated responses; without following the
next-page token we silently ingested only the first 100 records.

Refs: #1187
```

Avoid `fix stuff`, `wip`, `asdf`. Squash noise before requesting review.

**Never commit:** credentials, API keys, tokens, `.env` files, private keys, database dumps, research data of any meaningful size, or generated artefacts. Use Git LFS for large binaries that genuinely must be versioned; use object storage for data.

If a secret is committed, treat it as compromised: **rotate it first**, then clean history. Removing the commit is not sufficient - a force-pushed commit remains reachable via the GitHub API for some time, and public repositories are scraped within seconds. Notify the technical lead, and open a GitHub security advisory if the exposure affected a deployed service.

Enable **push protection** (part of GitHub secret scanning) at the organisation level so pushes containing recognised credential patterns are blocked before they land.

### 3.4 Code review

- Every change to `main` goes through a pull request. **No exceptions**, including for maintainers.
- Minimum one approving reviewer. Two for changes touching authentication, identifiers, persistence guarantees, or anything that writes to production data.
- Author must not approve their own PR.
- PRs should be under ~400 changed lines where practicable. Split larger work.
- CI must pass before merge.

**PR description must include:** what changed, why, how it was tested, and any migration or rollback steps. Enforce this with `.github/pull_request_template.md`:

```markdown
## What changed


## Why


## How this was tested


## Risk and rollback
<!-- Migrations? Config changes? How do we back this out? -->

## Checklist
- [ ] Tests added or updated
- [ ] Docs / README / CHANGELOG updated
- [ ] No secrets or data files in the diff
- [ ] Linked issue: Closes #
```

**CODEOWNERS.** Route reviews to the people who own the affected area, and use it to enforce the two-reviewer rule on sensitive paths:

```
# .github/CODEOWNERS
*                       @APPN/engineering
/src/identifiers/       @APPN/engineering @APPN/tech-leads
/infrastructure/        @APPN/platform
/warehouse/models/      @APPN/data-engineering
/.github/workflows/     @APPN/platform
```

**Draft PRs** are the right tool for work-in-progress. Open one early to surface direction, and mark it ready for review when CI is green - do not request review on a red build.

Use **suggested changes** for small concrete fixes; it saves a round trip. Resolve conversations yourself only when you have addressed them, not to clear the count.

**Reviewers check:** correctness, error handling, test coverage of the new behaviour, security implications, readability, and whether the change matches the stated intent. Reviewers do *not* comment on formatting - that is the formatter's job.

**Review tone.** Ask questions rather than issue commands. "What happens if this list is empty?" lands better than "this will crash." Distinguish blocking concerns from suggestions; prefix optional comments with `nit:`.

### 3.5 Documentation

- **Public functions, classes and modules** must have docstrings/doc comments describing purpose, parameters, return values and raised errors.
- **Comments explain *why*, not *what*.** If the code needs a comment to explain what it does, rename things instead.
- **Architecture decisions** that constrain future work are recorded as short ADRs in `docs/decisions/` - context, decision, consequences, one page maximum.
- **Runbooks** for anything on-call-adjacent: how to restart it, what its alerts mean, what its dependencies are, who to escalate to.
- Documentation lives in the repository, next to the code, and is updated in the same PR as the change it describes.

```python
# Bad: restates the code
# increment the counter
counter += 1

# Good: explains the non-obvious
# RVA rejects requests above 5 req/s with a 429 that has no Retry-After
# header, so we self-limit rather than react.
time.sleep(0.2)
```

### 3.6 Testing

| Test type | What it covers | Expectation |
|---|---|---|
| Unit | Single function/class, no I/O | Fast, deterministic, the bulk of the suite |
| Integration | Component boundaries - DB, API, filesystem | Against ephemeral/containerised dependencies |
| End-to-end | Critical user or pipeline paths | Few, but they must exist |
| Data validation | Schema, ranges, nullability, referential integrity | Runs in the pipeline, not only in CI |

**Requirements**

- New features come with tests. Bug fixes come with a test that fails before the fix.
- Tests must not depend on execution order, network access to third parties, or wall-clock time. Freeze time and mock external services.
- Target ≥80% line coverage on library and pipeline code. Coverage is reported in CI but does not fail the build - it is a smoke detector, not a goal. 100% coverage of trivial getters proves nothing.
- Test names describe behaviour: `test_ingest_retries_on_transient_503`, not `test_ingest_2`.
- Use the Arrange-Act-Assert structure with visible separation.

**Scientific code specifically:** where a calculation has a known-correct reference (published worked example, prior implementation, hand calculation), encode it as a regression test. Numerical comparisons use tolerances, never `==` on floats.

### 3.7 Error handling and logging

- Never swallow exceptions silently. If you catch, either handle meaningfully, or log and re-raise.
- Catch specific exception types, not bare catch-alls.
- Fail fast on invalid configuration at startup rather than at first use.
- Use structured logging (key-value or JSON) at `INFO` for lifecycle events, `WARNING` for recoverable anomalies, `ERROR` for failures, `DEBUG` for diagnostics. `print()` is not logging.
- **Never log** credentials, tokens, full request bodies containing personal information, or embargoed research data.
- Include a correlation/request ID in logs for any service handling concurrent requests.

### 3.8 Dependencies and reproducibility

- Every project declares dependencies in a manifest **and** commits a lockfile.
- Pin the runtime version explicitly (`.python-version`, `.nvmrc`, `renv.lock`, `FROM python:3.12-slim`).
- Prefer well-maintained, widely-used libraries over novel ones. Check licence compatibility and last release date before adding a dependency.
- Adding a dependency is a design decision - justify it in the PR. A 30-line utility is often cheaper than a transitive dependency tree.
- **Dependabot must be enabled** on every repository - both security updates and version updates. Configure it in `.github/dependabot.yml`:

```yaml
version: 2
updates:
  - package-ecosystem: "pip"
    directory: "/"
    schedule:
      interval: "weekly"
    open-pull-requests-limit: 5
    groups:
      dev-dependencies:
        patterns: ["pytest*", "ruff", "mypy"]

  - package-ecosystem: "github-actions"
    directory: "/"
    schedule:
      interval: "monthly"
```

  Group low-risk updates so the PR queue stays reviewable. Security alerts are triaged within one week; critical-severity alerts on deployed services within 48 hours.
- Containerise anything with non-trivial system-level dependencies (GDAL, image processing libraries, R spatial stacks).

### 3.9 Security

- **Secrets** come from environment variables or a secrets manager (Azure Key Vault, AWS Secrets Manager, Vault). Never from source, never from config files in the repo.
- Commit a `.env.example` with keys and dummy values; never the real `.env`.
- **All input is untrusted** - including uploaded files, filenames, query parameters and data retrieved from external systems.
- Parameterise every database query. String-concatenated SQL is a blocking review finding.
- Enforce TLS on all external endpoints. Validate certificates; do not disable verification "temporarily".
- Apply least privilege to service accounts, storage keys and database roles.
- Enable GitHub **secret scanning with push protection**, **Dependabot alerts**, and **CodeQL code scanning** (default setup is sufficient for most repositories) on every repository.
- Store CI credentials as GitHub Actions **secrets** (repository or environment scope), never as workflow inputs or repository variables. Use **environments** with required reviewers for production deployment secrets.
- Prefer **OIDC federation** over long-lived cloud credentials in Actions: configure a trust relationship with Azure/AWS and mint short-lived tokens per run. Long-lived cloud keys in repository secrets are a standing liability.
- Add a `SECURITY.md` to public repositories describing how to report a vulnerability, and enable **private vulnerability reporting**.
- Handle personal information (researcher contact details, user accounts) in line with the Privacy Act and APPN's data governance policy. Collect the minimum; delete when no longer needed.

### 3.10 Licensing, citation and attribution

- Default open-source licence for APPN code is **Apache 2.0** or **MIT** unless a partner agreement, funding condition or dependency licence requires otherwise. Confirm with the project lead before choosing.
- Every source file in a released library carries a licence header where the language convention supports it.
- Any repository whose outputs may be cited in a publication includes a `CITATION.cff` in the repository root, from which GitHub renders a "Cite this repository" widget automatically.
- Where software needs to be citable, archive each release to an archival repository that mints a DOI, and put the badge in the README. Configure the integration before creating the release, so subsequent releases are archived automatically.
- Releases are created from annotated, signed tags following [semantic versioning](https://semver.org/) (`v1.4.0`). Release notes are generated from Conventional Commits and then edited for humans - auto-generated notes alone are a changelog, not release notes.
- GitHub's dependency graph and licence detection only work if the licence is a recognised SPDX file in the root. Use the standard text; do not paraphrase it.
- Third-party code copied into the repository retains its original licence and attribution, recorded in `NOTICE` or `THIRD-PARTY.md`.

### 3.11 Continuous integration - GitHub Actions

Minimum CI pipeline for every repository:

```
lint → format check → type check → unit tests → integration tests → build → security scan
```

- CI runs on every pull request and on every push to `main`.
- CI must be reproducible locally - anything CI runs, a developer can run with one command (`make check`, `just ci`, or a documented script). Workflows that call that same script avoid drift between local and CI behaviour.
- Fail the build on lint errors, not just test failures. A warning that never blocks is a warning nobody fixes.
- Deployment is automated. Manual deployment steps are documented as a stopgap, and tracked as technical debt.

**Workflow standards**

- **Pin actions to a full commit SHA**, not a tag. Tags are mutable; a compromised action tag is a supply-chain compromise of every repository using it.

  ```yaml
  - uses: actions/checkout@11bd71901bbe5b1630ceea73d27597364c9af683  # v4.2.2
  ```

- **Set least-privilege permissions** at the top of every workflow. The default is too broad:

  ```yaml
  permissions:
    contents: read
  ```

  Grant additional scopes (`id-token: write`, `packages: write`) per job, not per workflow.

- **Cancel superseded runs** to save minutes:

  ```yaml
  concurrency:
    group: ${{ github.workflow }}-${{ github.ref }}
    cancel-in-progress: true
  ```

- **Cache dependencies** using the setup actions' built-in caching (`setup-python` with `cache: pip`, `setup-node` with `cache: npm`), keyed on the lockfile.
- **Matrix builds** for anything that must support multiple runtime versions or operating systems.
- **Never use `pull_request_target`** unless you fully understand the risk - it runs with write permissions and access to secrets in the context of untrusted code.
- Do not interpolate untrusted input (`github.event.issue.title`, branch names, PR bodies) directly into `run:` blocks - pass it via `env:` to avoid script injection.
- Use **reusable workflows** or a shared `appn/.github` repository for patterns repeated across projects, rather than copy-pasting YAML between repositories.
- Publish test results and coverage as job summaries or PR comments so reviewers see them without opening logs.

**Reference workflow**

```yaml
name: CI

on:
  pull_request:
  push:
    branches: [main]

permissions:
  contents: read

concurrency:
  group: ${{ github.workflow }}-${{ github.ref }}
  cancel-in-progress: true

jobs:
  check:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@11bd71901bbe5b1630ceea73d27597364c9af683  # v4.2.2

      - uses: actions/setup-python@42375524e23c412d93fb67b49958b491fce71c38  # v5.4.0
        with:
          python-version-file: ".python-version"
          cache: "pip"

      - name: Install
        run: pip install -e ".[dev]"

      - name: Lint
        run: ruff check .

      - name: Format check
        run: ruff format --check .

      - name: Type check
        run: mypy src/

      - name: Test
        run: pytest --cov=src --cov-report=term-missing
```

**Required status checks (optional).** Teams may add the jobs above to the branch protection rule as required checks. This is recommended once a project is stable, but not mandatory: without it, CI still reports failures on every commit and pull request, and reviewers are expected to look at them before approving.

### 3.12 Naming

Naming is the highest-leverage thing in this guide. A well-named function needs no comment; a badly named one needs a paragraph and still gets misused. These rules apply across languages - only the casing convention changes.

#### 3.12.1 Casing by language

| Construct | Python | R | SQL | TypeScript / JS | Shell | Go |
|---|---|---|---|---|---|---|
| Variable | `snake_case` | `snake_case` | `snake_case` | `camelCase` | `lower_snake` (local), `UPPER_SNAKE` (global/readonly) | `camelCase` |
| Function | `snake_case` | `snake_case` | `snake_case` | `camelCase` | `snake_case` | `camelCase` / `PascalCase` (exported) |
| Class / type | `PascalCase` | `PascalCase` (S4/R6) | - | `PascalCase` | - | `PascalCase` |
| Constant | `UPPER_SNAKE_CASE` | `UPPER_SNAKE_CASE` | `UPPER_SNAKE_CASE` | `UPPER_SNAKE_CASE` | `readonly UPPER_SNAKE` | `PascalCase` |
| Internal / private | `_leading_underscore` | `.leading_dot` or unexported | - | `#private` field | `_leading_underscore` | lowercase initial |
| File | `snake_case.py` | `kebab-case.R` | `snake_case.sql` | `kebab-case.ts` | `kebab-case.sh` | `snake_case.go` |

Never mix conventions within a file. If you are editing legacy code with a different convention, match the file and raise a separate PR to normalise it.

#### 3.12.2 Function names

**A function name is a verb phrase describing its effect.** The reader should be able to predict the return type from the name alone.

| Prefix | Meaning | Returns | Example |
|---|---|---|---|
| `get_` | Cheap, local lookup that always succeeds | The value | `get_metric_label(metric_code)` |
| `fetch_` / `load_` / `read_` | Retrieval involving I/O - network, disk, database | The value; may raise | `fetch_dataset_metadata(doi)` |
| `find_` / `lookup_` | Search that may legitimately find nothing | Optional / nullable | `find_record_by_reference(code)` |
| `list_` | Multiple items, possibly empty | Collection | `list_active_projects()` |
| `build_` / `make_` / `create_` | Constructs a new in-memory object | The new object | `build_export_manifest(records)` |
| `parse_` | String or bytes → structured value | Parsed value; raises on invalid input | `parse_iso_timestamp(raw)` |
| `serialise_` / `render_` / `format_` | Structured value → string or bytes | String | `format_export_row(measurement)` |
| `to_` / `as_` | Type conversion, no I/O | Converted value | `to_utc(local_timestamp)` |
| `validate_` | Checks and raises on failure | Nothing, or the validated value | `validate_reference_code(code)` |
| `is_` / `has_` / `can_` / `should_` | Predicate | Boolean only | `is_embargoed(dataset)` |
| `count_` / `sum_` / `mean_` | Aggregation | Number | `count_valid_measurements(dataset_id)` |
| `save_` / `write_` / `store_` | Persists somewhere | Nothing, or an identifier | `write_parquet_partition(df, path)` |
| `sync_` / `upload_` / `publish_` | Moves data to another system | Nothing, or a result summary | `publish_release_artefact(release)` |
| `handle_` / `on_` | Event or callback handler | Nothing | `handle_ingest_failure(error)` |
| `ensure_` | Idempotent - makes a condition true | Nothing | `ensure_bucket_exists(name)` |

**Rules**

- **`get_` must not do I/O.** If a function called `get_dataset()` opens an HTTP connection, callers will put it in a loop and be surprised by the latency. Use `fetch_`.
- **`is_`/`has_` must return a boolean and nothing else.** Not a count, not `None`, not an object.
- **Predicates must not mutate.** `is_valid(record)` that also writes a validation flag is a trap.
- **Never `and` in a function name.** `validate_and_save_record()` is two functions. Split it.
- **Avoid `process_`, `handle_`, `do_`, `manage_`, `run_` as the whole name.** `process_data()` says nothing. What process? What data? `normalise_measurement_units()` says something.
- **Avoid `_helper`, `_util`, `_impl`, `_wrapper` suffixes.** They describe the author's relationship to the code, not what it does. `_parse_page_token()` beats `_ingest_helper()`.
- **Don't number functions.** `calculate_v2()`, `process_data_new()`, `export_final()` - the version is in git. Rename and delete.
- **Match the antonym.** If you have `open_connection`, its counterpart is `close_connection`, not `end_connection`. Pair `start/stop`, `begin/end`, `add/remove`, `create/destroy`, `enable/disable`, `acquire/release` consistently.
- **Symmetric operations get symmetric names.** `serialise_crate` / `deserialise_crate`, not `serialise_crate` / `crate_from_json`.

```python
# Poor
def data(id): ...
def process_records(x): ...
def get_measurements(dataset_id): ...   # actually queries the database
def check_dataset(d): ...               # returns bool? raises? both?
def validate_and_store(record): ...     # two responsibilities

# Better
def fetch_record(reference_code: str) -> Record: ...
def normalise_measurement_units(measurements: list[Measurement]) -> list[Measurement]: ...
def fetch_measurements_for_dataset(dataset_id: str) -> list[Measurement]: ...
def is_dataset_publishable(dataset: Dataset) -> bool: ...
def validate_record(record: Record) -> Record: ...
def store_record(record: Record) -> None: ...
```

#### 3.12.3 Variable names

**A variable name describes the value, including its units and its state.**

- **Include units in the name** for any physical or temporal quantity: `timeout_seconds`, `area_m2`, `height_mm`, `file_size_bytes`, `temperature_celsius`. Unit-free names cause real errors - a `height` in millimetres passed to something expecting metres is a silent 1000× bug, and unit mismatches are among the most common defects in data code.
- **Include the state** where a value gets transformed through a pipeline: `raw_timestamp` → `parsed_timestamp` → `utc_timestamp`. Do not reuse one variable name for three different types of thing.
- **Say what kind of identifier it is.** `id` alone is never enough in a system carrying several kinds of identifier at once - external references, internal keys, persistent identifiers and correlation IDs. Use `dataset_doi`, `project_uuid`, `source_reference_code`, `db_row_id`, `request_id`.
- **Collections are plural; elements are singular.** `for measurement in measurements:`. Never `for x in list_of_stuff`.
- **Mappings say both sides:** `metric_code_to_label`, `dataset_id_by_project`. `mapping` and `lookup` alone are unhelpful.
- **Counts and indices are distinguishable:** `measurement_count` (how many), `measurement_index` (which one). Never `num` alone.
- **Booleans are positive.** `is_enabled`, not `is_not_disabled`. Negated names make conditionals unreadable (`if not is_not_disabled:`).
- **No type suffixes** unless the type is genuinely the salient fact: `records` not `records_list`, `config` not `config_dict`. Exception - where the same data exists in two forms: `records_json` vs `records_df`.
- **No Hungarian notation.** `strName`, `iCount`, `arrItems` - the type system or the reader's editor already knows.

| Avoid | Use |
|---|---|
| `data`, `info`, `stuff`, `obj`, `item`, `temp`, `tmp`, `val`, `result`, `output`, `res`, `ret` | The actual noun: `ingested_records`, `metric_summary`, `staged_manifest` |
| `df`, `df2`, `df_final`, `df_new` | `raw_measurements`, `cleaned_measurements`, `dataset_level_summary` |
| `flag` | `is_embargoed`, `should_retry` |
| `list1`, `arr`, `l` | `dataset_ids`, `pending_uploads` |
| `d`, `dict1`, `map` | `metric_code_to_label` |
| `n`, `cnt`, `num` | `record_count`, `retry_attempts` |
| `s`, `str1`, `text` | `raw_metadata_xml`, `error_message` |
| `t`, `time` | `started_at`, `elapsed_seconds`, `recorded_at` |
| `resp`, `r` | `upstream_response`, `search_response` |
| `e` (outside a short `except` block) | `ingest_error` |

**Acceptable short names.** Scope length justifies name length. In a three-line comprehension, `for r in records` is fine. In a forty-line function, it is not. Universally acceptable: `i`, `j` for loop indices; `x`, `y`, `z` for coordinates; `_` for a deliberately unused value; `df` inside a single short function whose entire purpose is one dataframe operation; `e` in a two-line `except` block.

**Timestamps.** Use `_at` for points in time and `_on` for dates: `ingested_at`, `published_on`. Duration uses explicit units: `retention_days`, `poll_interval_seconds`. Never `date` for something holding a datetime.

```python
# Poor
def proc(d, t=30):
    r = []
    for x in d:
        if x['v'] > 0 and x['ts'] > t:
            r.append(x)
    return r

# Better
def select_recent_positive_measurements(
    measurements: list[Measurement],
    min_age_days: int = 30,
) -> list[Measurement]:
    cutoff_date = date.today() - timedelta(days=min_age_days)
    return [
        measurement
        for measurement in measurements
        if measurement.value_numeric > 0 and measurement.recorded_on > cutoff_date
    ]
```

#### 3.12.4 Reserved words and name collisions

Every language reserves some identifiers, and most reserve more in practice than in the specification - builtins, standard library names, framework conventions and SQL dialect keywords all cause collisions. Some collisions are compile errors; the dangerous ones are the silent shadowing bugs.

**The rule: rename the concept, do not mangle the word.** Prefer a more specific, more accurate name over a decorated one.

| Reserved / colliding | Avoid | Prefer |
|---|---|---|
| `class` (Python, JS) | `class_`, `klass`, `cls_` | `record_class`, `severity_class`, `css_class` |
| `id` (Python builtin, SQL-ambiguous) | `id_`, `Id` | `dataset_id`, `record_id`, `external_identifier` |
| `type` (Python builtin, TS keyword) | `type_`, `typ` | `record_type`, `sensor_type` |
| `input` (Python builtin) | `input_` | `input_path`, `raw_input_text` |
| `from` (Python, SQL) | `from_` | `source_url`, `sender`, `valid_from_date` |
| `filter`, `format`, `hash`, `next`, `object`, `list`, `dict` (Python builtins) | `list_`, `dict_` | `pending_uploads`, `metric_code_to_label` |
| `c`, `t`, `data`, `df`, `mean`, `rep` (R base) | - | `measurements`, `mean_value` |
| `order`, `user`, `group`, `value`, `date`, `end`, `key`, `table` (SQL) | `"order"`, `[user]`, `order_` | `sort_order`, `account_user`, `value_numeric`, `recorded_on` |
| `interface`, `enum`, `new`, `default` (TypeScript) | `interface_` | `contract_shape`, `default_config` |
| `PATH`, `HOME`, `IFS`, `USER`, `PWD` (Shell) | - | `SCRIPT_PATH`, `APPN_HOME_DIR` |

**When a trailing underscore is acceptable.** Only where the reserved word is genuinely the correct domain term and no better synonym exists - most often when mirroring an external schema field you do not control. In Python this is the PEP 8-sanctioned convention (`class_`, `lambda_`), so use it rather than a misspelling like `klass` or `clazz`. Comment the reason at the definition.

**Prefixing with `appn_`.** Use an `appn_` (or subsystem) prefix where the name lives in a *shared namespace* and collision is a real operational risk, not merely a linguistic one:

| Context | Convention | Example |
|---|---|---|
| Environment variables | Always prefix | `APPN_PORTAL_DATABASE_URL`, `APPN_INGEST_SOURCE_URL` |
| Database schemas | Prefix the schema, not every table | `appn_analytics.measurement` |
| Custom SQL functions and macros | Prefix | `appn_normalise_reference_code()` |
| Published package names | Prefix | `appn-ingest`, `appn-portal-client` |
| Public API custom headers | Prefix | `X-APPN-Request-Id` |
| Custom fields extending a third-party schema | Prefix | `appn_node_code`, `appn_embargo_until` |
| Docker images and cloud resource groups | Prefix | `appn/ingest:1.4.0`, `rg-appn-portal-prod` |
| Kubernetes / infrastructure tags | Prefix | `appn.org.au/managed-by` |

Do **not** prefix ordinary internal code. `appn_calculate_summary()` inside the `appn_ingest` package is redundant noise - the package name already provides the namespace. Prefixing is for flat namespaces (environment variables, OS-level names, extension fields in someone else's schema) where nothing else disambiguates.

**Reserved words in data.** Column names arriving from external systems, exports or user-supplied CSVs will collide with SQL keywords sooner or later. Handle this once, in a deterministic sanitisation function at the ingestion boundary - lowercase, replace non-alphanumerics with underscores, prefix a leading digit, and suffix a reserved word - and record the original name alongside the sanitised one so the mapping is recoverable. Never let ad-hoc quoting of identifiers propagate downstream.

```python
SQL_RESERVED_WORDS = frozenset({"order", "user", "group", "value", "date", "end", "key"})


def sanitise_column_name(raw_name: str) -> str:
    """Convert an arbitrary source column name into a safe SQL identifier."""
    cleaned = re.sub(r"[^a-z0-9]+", "_", raw_name.strip().lower()).strip("_")
    if not cleaned:
        raise ValueError(f"Column name is empty after sanitisation: {raw_name!r}")
    if cleaned[0].isdigit():
        cleaned = f"col_{cleaned}"
    if cleaned in SQL_RESERVED_WORDS:
        cleaned = f"{cleaned}_value"
    return cleaned
```

#### 3.12.5 Names across boundaries

Names must survive the trip between layers. Pick the canonical form once and transform at a single, explicit boundary.

- **Database and SQL:** `snake_case` table and column names, singular table names (`measurement`, not `measurements`). Foreign keys are `<referenced_table>_id`.
- **JSON APIs:** `camelCase` keys for JSON consumed by a browser front-end; `snake_case` where the API is primarily machine-to-machine or follows an external standard. Decide once per API, document it, and enforce it in the serialisation layer - never leave individual endpoints to choose.
- **Environment variables:** `UPPER_SNAKE_CASE` with a project prefix - `APPN_PORTAL_DATABASE_URL`, `APPN_INGEST_SOURCE_URL`. The prefix prevents collisions on shared hosts and makes it obvious which service owns a setting.
- **Config keys:** mirror the environment variable name minus the prefix, lowercased (`database_url`, `source_url`), so the mapping is mechanical.
- **CLI flags:** `--kebab-case`, long form always available; short form only for the two or three most-used options.
- **Metrics and log fields:** `snake_case`, namespaced by subsystem: `ingest_records_fetched_total`, `portal_request_duration_seconds`.

The transformation between conventions happens in exactly one place - a serialiser, a staging view, a config loader. Scattered ad-hoc renaming is where field names quietly drift apart.

### 3.13 Other style fundamentals

- **Indentation and formatting** are enforced by an auto-formatter. Do not argue about them.
- **Line length:** 88-100 characters, per the language's formatter default.
- **Encoding:** UTF-8 everywhere. LF line endings (`.gitattributes` to enforce).
- **No commented-out code.** Git remembers it; delete it.
- **No dead code, no unused imports, no `TODO` without an issue reference** (`# TODO(#412): handle paginated responses`).
- **Magic numbers and strings** become named constants. `MAX_RETRIES = 5`, not a bare `5` on line 340.
- **Functions do one thing.** If you cannot name it without "and", split it. If it exceeds ~50 lines or four levels of nesting, it is doing too much.
- **Limit positional parameters to about four.** Beyond that, pass a structured object or use keyword-only arguments - five positional arguments at a call site are unreadable and easy to transpose.
- **Return early.** Guard clauses at the top beat deeply nested happy paths.

---

## 4. Python

Python is the primary language for APPN data pipelines, services, APIs and analysis.

### 4.1 Baseline

| Item | Standard |
|---|---|
| Version | 3.11+ (3.12 preferred for new projects) |
| Style guide | PEP 8, as enforced by the formatter |
| Formatter | **Ruff format** (or Black) - line length 88 |
| Linter | **Ruff** |
| Type checker | **mypy** or **pyright**; strict mode recommended, not required |
| Testing | **pytest** |
| Packaging | `pyproject.toml`, PEP 621 metadata |
| Environments | `uv` (preferred), `poetry`, or `venv` + `pip-tools` |
| Docstrings | Google or NumPy style - pick one per repository |

### 4.2 Conventions

```python
"""Retrieve records from an upstream catalogue API."""

from __future__ import annotations

import logging
from collections.abc import Iterator
from dataclasses import dataclass

import httpx

logger = logging.getLogger(__name__)

DEFAULT_TIMEOUT_SECONDS = 30
MAX_RETRIES = 5


@dataclass(frozen=True, slots=True)
class SourceRecord:
    """A single record retrieved from an upstream source.

    Attributes:
        identifier: The source-scoped identifier for this record.
        updated_at: UTC timestamp of the record's last modification.
        payload: Raw response body, unparsed.
    """

    identifier: str
    updated_at: str
    payload: str


def fetch_records(
    endpoint: str,
    page_size: int = 100,
    *,
    timeout: float = DEFAULT_TIMEOUT_SECONDS,
) -> Iterator[SourceRecord]:
    """Yield every record available from an upstream catalogue API.

    Follows pagination tokens until the source reports no more pages.

    Args:
        endpoint: Base URL of the catalogue API.
        page_size: Records requested per page.
        timeout: Per-request timeout in seconds.

    Yields:
        Each record in source order.

    Raises:
        IngestError: If the endpoint returns a malformed or error response.
    """
    ...
```

**Naming specifics**

- `snake_case` for functions, variables and modules; `PascalCase` for classes; `UPPER_SNAKE_CASE` for module-level constants; a single leading underscore for internal helpers (`_parse_page_token`). Double leading underscores are for name mangling and are almost never what you want.
- **Modules are singular nouns describing a subject area:** `ingest.py`, `identifiers.py`, `validation.py`. Not `utils.py`, `helpers.py`, `common.py`, `misc.py` - these become dumping grounds with no coherent purpose. If code genuinely does not belong anywhere, that is a design signal, not a naming problem.
- **Packages are short, lowercase, no underscores** where possible: `appn_portal`, `appn.ingest`.
- **Classes are noun phrases**, not verbs: `RecordFetcher`, `RecordValidator`, `SourceRecord`. Avoid `-Manager`, `-Handler`, `-Processor`, `-Helper` suffixes unless the class really is a manager of something specific - `ConnectionPool` beats `ConnectionManager`.
- **Exceptions end in `Error`** and name the failure: `IngestError`, `InvalidReferenceCodeError`, `IdentifierCollisionError`. Not `IngestException`, not `MyError`.
- **Type aliases and generics are descriptive:** `ReferenceCode = NewType("ReferenceCode", str)` is far better than passing bare `str` around a codebase with six kinds of identifier. `TypeVar` names use `PascalCase` (`RecordT`), not single letters, except in genuinely generic container code.
- **Enums are singular; members are `UPPER_SNAKE_CASE`:** `class IngestStatus(StrEnum): PENDING / IN_PROGRESS / FAILED`.
- **Private-by-default in modules:** anything not intended for import gets a leading underscore, and `__all__` declares the public surface explicitly.
- **Test names describe the scenario and expected outcome:** `test_fetch_records_follows_page_token`, `test_validate_reference_code_rejects_whitespace`. Fixtures are named for what they provide (`stub_catalogue_endpoint`, `sample_measurement`), not `fixture1`.
- **Avoid shadowing builtins:** `id`, `type`, `list`, `dict`, `input`, `filter`, `format`, `hash`, `next`, `object`. Use `record_id`, `record_type`, `input_path`.

**Other rules**

- **Type hints are mandatory** on all public function signatures. Use `from __future__ import annotations` for forward references.
- **Use `pathlib.Path`**, never string concatenation or `os.path.join` for new code.
- **Never use mutable default arguments** (`def f(items: list = [])`). Use `None` and initialise inside.
- **Prefer f-strings** for formatting; use `%`-style lazy formatting in logging calls (`logger.info("Fetched %d records", n)`).
- **Context managers** for all resources - files, connections, locks, temp directories.
- **Dataclasses or Pydantic models** for structured data. Bare dicts passed between functions are a code smell; you lose type safety and discoverability.
- **Prefer generators** over building large lists in memory when processing datasets.
- **Custom exception hierarchy** per package, rooted in one base exception (`class APPNError(Exception)`).
- **`if __name__ == "__main__":`** guard on any module that can be executed.
- **CLIs** use `argparse` or `typer` - not `sys.argv` parsing by hand.

### 4.3 Data and scientific Python

- Use `pandas` or `polars` for tabular work; be explicit about dtypes on load, especially for identifiers that look numeric but are not (reference codes, site codes, postcodes).
- Avoid chained assignment (`df[df.a > 1]['b'] = 2`); use `.loc`.
- Set a seed for anything stochastic, and log it.
- Validate dataframes at pipeline boundaries with `pandera`, `pydantic` or explicit assertions - column presence, dtypes, value ranges, null rules.
- Prefer vectorised operations over `.iterrows()`. If you must iterate, say why in a comment.
- Store intermediate outputs in **Parquet**, not CSV, where schema and type fidelity matter.

### 4.4 Notebooks

Jupyter notebooks are for exploration and communication, not production.

- Notebooks **must not** be the deployment artefact for a pipeline. Extract logic into importable modules; the notebook calls them.
- Clear outputs before committing, or use `nbstripout` / `jupytext` to keep diffs readable.
- Every committed notebook must run top-to-bottom on a fresh kernel. If it does not, it is broken.
- Notebooks that support a publication are pinned to an environment (lockfile or container image) and archived alongside the results.

---

## 5. R

R is used for statistical analysis and research workflows across nodes.

| Item | Standard |
|---|---|
| Version | 4.3+ |
| Style guide | [tidyverse style guide](https://style.tidyverse.org/) |
| Formatter | `styler` |
| Linter | `lintr` |
| Testing | `testthat` (3rd edition) |
| Environments | `renv` - `renv.lock` committed |
| Packages | `usethis` + `devtools` scaffolding; `roxygen2` documentation |

**Naming specifics**

- `snake_case` for objects and functions. Do not use `.` as a word separator in names - it collides with S3 method dispatch (`summary.myclass` means something specific).
- Functions are verb phrases (`calculate_summary_stats`, `read_measurement_csv`); objects are noun phrases (`raw_measurements`, `metric_lookup`).
- Do not name variables after base functions: `data`, `df`, `c`, `t`, `mean`, `sum`, `max`, `length`, `rep`. Assigning to `c` breaks vector construction in confusing ways.
- Column names in tibbles follow the same `snake_case` convention as the database, so joins and `dplyr` verbs read consistently end to end.
- Predicate functions are `is_`/`has_` prefixed and return a length-one logical.
- S3 classes are `snake_case` (`appn_measurement`); R6/S4 classes are `PascalCase`.
- Test files are `tests/testthat/test-<topic>.R`, and `test_that()` descriptions read as sentences: `test_that("summary returns NA for empty input", ...)`.

**Other rules**

- Assign with `<-`, not `=`.
- **Never call `setwd()`** in committed code. Use the `here` package or project-relative paths.
- **Never call `rm(list = ls())`** - it does not give you a clean session and hides state problems. Restart R instead.
- Do not use `attach()`.
- `library()` calls go at the top of the script only. Package code uses `::` and a `DESCRIPTION` `Imports:` entry - never `library()` inside a function.
- Explicitly set `stringsAsFactors = FALSE` if on a legacy R version; on 4.x this is the default and should not be overridden.
- Use `set.seed()` for any stochastic analysis, and record the value in the output.
- Prefer `vapply()` over `sapply()` - it asserts the return type.
- Long analysis scripts should be split into functions and sourced, or converted to a package. A 900-line script is not maintainable.
- Use `sessionInfo()` or `renv::snapshot()` output in the results directory for any analysis supporting a publication.

```r
#' Summarise measurement values by dataset
#'
#' @param values Numeric vector of recorded measurement values.
#' @param dataset_ids Character vector of dataset identifiers, same length as
#'   `values`.
#' @return A tibble with columns `dataset_id`, `measurement_count` and
#'   `mean_value`.
#' @export
summarise_measurements <- function(values, dataset_ids) {
  stopifnot(
    is.numeric(values),
    length(values) == length(dataset_ids)
  )

  tibble::tibble(
    dataset_id = dataset_ids,
    value = values
  ) |>
    dplyr::group_by(dataset_id) |>
    dplyr::summarise(
      measurement_count = dplyr::n(),
      mean_value = mean(value, na.rm = TRUE),
      .groups = "drop"
    )
}
```

---

## 6. SQL

Applies to analytical SQL, warehouse transformation models, migrations and application queries.

| Item | Standard |
|---|---|
| Formatter/linter | **SQLFluff** (dialect set per project) |
| Migrations | Versioned, forward-only, checked into the repo (Alembic, Flyway or equivalent) |

**Style**

- Keywords **UPPERCASE**, identifiers `lower_snake_case`.
- One column per line in `SELECT` lists; leading commas or trailing commas - consistent within a repository.
- Always alias tables meaningfully (`measurement AS m`, not `AS a`).
- **Never `SELECT *`** in production code or views. Column lists are contracts.
- Explicit `JOIN` syntax with `ON` clauses. No comma joins.
- CTEs over nested subqueries. Name each CTE for what it produces.
- Qualify every column with its table alias in multi-table queries.

```sql
WITH recent_measurements AS (
    SELECT
        m.dataset_id,
        m.recorded_at,
        m.metric_code,
        m.value_numeric
    FROM analytics.measurement AS m
    WHERE m.recorded_at >= DATEADD(DAY, -30, CURRENT_DATE)
      AND m.is_valid = TRUE
),

metric_summary AS (
    SELECT
        rm.metric_code,
        COUNT(*)              AS measurement_count,
        AVG(rm.value_numeric) AS mean_value
    FROM recent_measurements AS rm
    GROUP BY rm.metric_code
)

SELECT
    ms.metric_code,
    ms.measurement_count,
    ROUND(ms.mean_value, 3) AS mean_value
FROM metric_summary AS ms
ORDER BY ms.measurement_count DESC;
```

**Naming specifics**

- **Tables are singular nouns:** `measurement`, `dataset`, `metric_definition`. Not `tbl_measurements`, not `MeasurementRecords`.
- **Columns never repeat the table name:** `dataset.name`, not `dataset.dataset_name`. The exception is the primary key, which is `<table>_id` (`dataset_id`) so joins read naturally and `USING` works.
- **Foreign keys match the referenced primary key exactly:** `measurement.dataset_id` → `dataset.dataset_id`.
- **Booleans are `is_`/`has_` prefixed** and `NOT NULL` with a default: `is_valid`, `is_embargoed`, `has_attachments`.
- **Timestamps use `_at` (timestamptz) and dates use `_on`:** `created_at`, `ingested_at`, `recorded_on`. Audit columns are consistently `created_at`, `updated_at`, `deleted_at`.
- **Aggregates state the operation and the unit:** `measurement_count`, `mean_duration_seconds`, `total_size_bytes`. Not `cnt`, `avg`, `sum1`.
- **Aliases are meaningful abbreviations of the table,** stable across the codebase: `measurement AS m`, `dataset AS ds`. Never `a`, `b`, `t1`, `t2`.
- **CTEs are named for what they produce, as plural nouns or descriptive phrases:** `recent_measurements`, `datasets_with_attachments`, `deduplicated_records`. Not `cte1`, `temp`, `final`.
- **Constraints and indexes are self-describing:** `pk_dataset`, `fk_measurement_dataset`, `uq_dataset_reference_code`, `ix_measurement_recorded_on`, `ck_measurement_value_non_negative`. Auto-generated constraint names are unreadable in error messages, which is exactly when you need to read them.
- **Reserved words are never used as identifiers** - no columns called `order`, `user`, `group`, `value`, `date`, `end`. If you find yourself quoting an identifier, rename it.

**Warehouse model naming**

Where SQL is organised into layered transformation models, prefix each model with its layer so the dependency direction is visible from the name alone:

| Layer | Pattern | Example |
|---|---|---|
| Staging | `stg_<system>__<entity>` | `stg_appn_portal__measurement` |
| Intermediate | `int_<entity>_<verb>` | `int_measurements_deduplicated` |
| Fact | `fct_<business_process>` | `fct_measurement` |
| Dimension | `dim_<entity>` | `dim_dataset`, `dim_metric` |

Double underscore separates the source system from the entity; single underscore separates words. Staging models are one-to-one with a source table and carry no business logic.

**Other rules**

- **Parameterised queries only** in application code. No string interpolation of user input, ever.
- Every model or view has a description and, at minimum, uniqueness and not-null assertions on its key, run as part of the pipeline.
- Model layers are explicit: staging → intermediate → marts. Staging models do renaming and casting only; no business logic.
- Materialisation choice is deliberate and documented - a view for cheap logic, a materialised table or incremental load for expensive or large models.
- Migrations are reversible in principle and tested on a copy of production-shaped data before release.
- No `DELETE`/`UPDATE` without a `WHERE` clause; require explicit review for any destructive statement.
- Timestamps are stored in UTC with timezone awareness. Convert for display only.

---

## 7. JavaScript and TypeScript

For data portals, web front-ends and Node services.

| Item | Standard |
|---|---|
| Language | **TypeScript** for all new code; `strict: true` |
| Runtime | Active Node.js LTS |
| Formatter | **Prettier** |
| Linter | **ESLint** with `typescript-eslint` |
| Testing | **Vitest** or **Jest**; **Playwright** for E2E |
| Package manager | One per repo - `npm`, `pnpm`, or `yarn` - lockfile committed |

**Rules**

- **No `any`.** Use `unknown` and narrow, or define the type. Escape hatches need an inline comment justifying them.
- `const` by default, `let` when reassignment is needed, **never `var`**.
- Named exports over default exports - they refactor and autocomplete better.
- `async/await` over raw promise chains. Every `await` that can reject is handled or deliberately propagated.
- Use strict equality (`===`), and `??` / `?.` rather than truthiness checks that mis-handle `0` and `""`.
- Validate all external data at the boundary with a runtime schema validator (`zod`, `valibot`). TypeScript types vanish at runtime; API responses do not.
- Prefer immutable updates; avoid mutating function arguments.
**Naming specifics**

- `camelCase` for variables and functions, `PascalCase` for types, interfaces, enums and React components, `UPPER_SNAKE_CASE` for module-level constants.
- **No `I` prefix on interfaces** (`Dataset`, not `IDataset`) and no `T` prefix on types. That convention belongs to other ecosystems.
- **Types are noun phrases; props types are `<Component>Props`:** `DatasetCardProps`, `IngestStatus`, `MeasurementFilter`.
- **Discriminated unions use a `kind` or `status` field** with literal string members named for the state: `{ kind: "loading" } | { kind: "loaded"; records: Record[] } | { kind: "error"; message: string }`.
- **Event handlers:** the prop is `on<Event>` (`onSelectDataset`), the implementation is `handle<Event>` (`handleSelectDataset`). Keeping these distinct makes it obvious which side of the boundary you are on.
- **Hooks start with `use` and name what they return or manage:** `useDatasetSearch`, `useIngestStatus`. Not `useData`, not `useCustomHook`.
- **Async functions that fetch are named for the resource:** `fetchDatasetById`, `fetchProjectSummary`. Reserve `load` for local or bundled resources.
- **Components are noun phrases describing what is rendered:** `DatasetCard`, `MetricFilterPanel`, `IngestStatusBadge`. Not `Wrapper`, `Container`, `Component1`, `MyThing`.
- **Zod schemas are `<Type>Schema`**, with the inferred type taking the plain name: `const DatasetSchema = z.object({...}); type Dataset = z.infer<typeof DatasetSchema>;`.
- **Files:** `kebab-case.ts` for modules, matching the primary export (`dataset-search.ts` exports `useDatasetSearch`). React component files use `PascalCase.tsx` matching the component. Tests sit beside the file as `<name>.test.ts`.
- **Avoid abbreviations** other than the universally understood (`id`, `url`, `api`, `db`, `http`). `resp`, `cfg`, `btn`, `usr`, `msg` save four characters and cost clarity.

**Front-end specifics**

- Components are small and focused; extract when a component exceeds ~200 lines.
- Business logic lives in hooks or plain modules, not inside JSX.
- Keys in lists are stable identifiers, never array indices.
- **Accessibility is not optional** for public-facing APPN portals: semantic HTML, keyboard navigability, labelled form controls, sufficient colour contrast, meaningful `alt` text. Target WCAG 2.1 AA.
- Never put secrets in client-side code or `NEXT_PUBLIC_*`-style variables.

---

## 8. Shell scripting

**We recommend Bash.** Bash 4+ is the suggested default for shell scripting at APPN - it is present on effectively every platform we deploy to, widely understood across the team, and well served by tooling (ShellCheck, `shfmt`, `bats`). Choosing it by default means scripts are readable and debuggable by whoever inherits them.

That said, use judgement. POSIX `sh` is a sensible choice for minimal containers or genuinely trivial scripts - just declare it with `#!/bin/sh` and stay within POSIX syntax rather than reaching for `[[ ]]`, arrays or `local`. Writing Bash constructs under a `#!/bin/sh` shebang is a common failure that only surfaces on the one host without Bash. Other shells (`zsh`, `fish`) are fine interactively but should not be committed as project scripts, since they are not reliably installed on runners and containers.

| Item | Recommendation |
|---|---|
| Shell | **Bash 4+** (`#!/usr/bin/env bash`) by default |
| Linter | **ShellCheck** - warnings fail CI |
| Formatter | **shfmt** (`-i 4 -ci`) |
| Testing | **bats-core** for anything with non-trivial logic |
| Size guide | ~100 lines - beyond that, consider Python |

Shell suits glue and orchestration: invoking other programs, moving files, wiring up CI steps. Once a script needs structured data, JSON manipulation beyond a simple `jq` filter, non-trivial arithmetic, or error handling more nuanced than exit-on-failure, Python is usually the better tool.

```bash
#!/usr/bin/env bash
#
# Sync generated output files to object storage.
# Usage: sync-metadata.sh <source-dir> <remote-target>

set -euo pipefail
IFS=$'\n\t'

readonly SOURCE_DIR="${1:?source directory required}"
readonly REMOTE_TARGET="${2:?remote target required}"
readonly LOG_PREFIX="[sync-metadata]"

log() {
    printf '%s %s %s\n' "${LOG_PREFIX}" "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$*" >&2
}

main() {
    if [[ ! -d "${SOURCE_DIR}" ]]; then
        log "ERROR: source directory does not exist: ${SOURCE_DIR}"
        exit 1
    fi

    log "Syncing ${SOURCE_DIR} -> ${REMOTE_TARGET}"
    rclone sync "${SOURCE_DIR}" "${REMOTE_TARGET}" --checksum
    log "Sync complete"
}

main "$@"
```

**Rules**

- `#!/usr/bin/env bash` shebang, and **always** `set -euo pipefail`. Set `IFS=$'\n\t'` where you iterate over filenames.
- **Quote every variable expansion**: `"${var}"`. Unquoted variables are the single most common shell bug.
- Use `[[ ]]` over `[ ]`.
- Use `readonly` for constants and `local` for function variables. Globals and constants are `UPPER_SNAKE_CASE`; locals are `lower_snake_case` - the casing tells the reader the scope at a glance.
- Do not use names that collide with shell builtins or common environment variables: `PATH`, `HOME`, `USER`, `IFS`, `PWD`, `test`, `echo`.
- Never parse `ls` output; use globs or `find -print0` with `read -d ''`.
- Provide a usage message and validate arguments before doing any work.
- Destructive operations (`rm -rf`, `rclone delete`) require an explicit confirmation flag or a `--dry-run` default.
- Log to stderr; keep stdout for the script's actual output so it can be piped.

---

## 9. Configuration, containers and infrastructure

### 9.1 YAML / JSON / TOML

- Two-space indentation for YAML; never tabs.
- Quote strings that could be misread as booleans, nulls or numbers (`"yes"`, `"no"`, `"on"`, `"1.10"`).
- Validate configuration against a schema at application startup and fail with a clear message naming the offending key.
- Keep environment-specific values in environment-specific files; keep the shape identical across environments.
- Comment non-obvious settings - especially timeouts, retry counts and buffer sizes, which are usually the result of a hard-won lesson.

### 9.2 Docker

- Pin base images to a specific tag and, for production, a digest. `latest` is not a version.
- Multi-stage builds; the runtime stage contains no compilers, no build caches, no source tarballs.
- Run as a non-root user.
- Order layers cheapest-and-most-stable first (system packages → dependency manifests → dependency install → application code) so the cache actually helps.
- One process per container. Use the orchestrator for supervision.
- Include a `HEALTHCHECK` for long-running services.
- `.dockerignore` excludes `.git`, tests, local data and secrets.

### 9.3 Infrastructure as code

- All cloud infrastructure is defined in code (Terraform, Bicep, CloudFormation) and version-controlled. Console changes are for emergencies, and are back-ported to code immediately.
- Remote state with locking; state files are never committed.
- Plan output is reviewed before apply, and posted as a PR comment by the workflow for production changes.
- Apply runs in a GitHub Actions **environment** (`production`) with required reviewers, so promotion is an explicit human approval rather than a merge side-effect.
- Resources are tagged consistently: owner, environment, project, cost centre, data classification.
- Secrets are referenced from a secrets manager, never inlined.

### 9.4 Web server configuration

Server configuration (nginx, Apache) is code and follows the same review rules.

- Configuration is templated and version-controlled, not hand-edited on the host.
- Test before reload (`nginx -t`) - automated in the deployment pipeline.
- Comment every non-default directive with its reason.
- Redirects and rewrites - particularly those serving persistent identifiers - are covered by automated tests asserting status codes and `Location` headers. A silently broken identifier redirect breaks the persistence guarantee that the identifier exists to provide.
- Set security headers by default: HSTS, `X-Content-Type-Options`, `Referrer-Policy`, and a Content-Security-Policy.

---

## 10. Other languages

For languages not covered above, apply this order of precedence:

1. **The language's dominant community standard** - Go: `gofmt` + Effective Go. Rust: `rustfmt` + Clippy. Java: Google Java Style + Checkstyle. C#: `dotnet format` + .NET conventions. MATLAB: MathWorks style guidance.
2. **The universal standards in §3**, which apply unchanged.
3. **Consistency with existing code in the repository**, which beats personal preference.

Before introducing a new language into APPN's stack, raise it with the technical lead. Every additional language is an ongoing maintenance and hiring commitment, not a one-off choice.

---

## 11. Checklists

### Before opening a pull request

- [ ] Formatter and linter run clean
- [ ] Type checks pass
- [ ] Tests added for new behaviour; full suite passes locally
- [ ] No secrets, credentials or data files in the diff
- [ ] Public functions documented
- [ ] Names follow §3.12 - verb-phrase functions, units on quantities, no `data`/`temp`/`result`
- [ ] README/CHANGELOG updated if behaviour or setup changed
- [ ] Commented-out code and debug statements removed
- [ ] PR description explains what, why, how tested, and rollback

### Reviewing a pull request

- [ ] Does it do what the description says?
- [ ] Are edge cases handled - empty input, nulls, duplicates, very large input?
- [ ] Are errors handled and surfaced usefully?
- [ ] Is any input from outside the system validated?
- [ ] Are the tests meaningful, or do they just execute the code?
- [ ] **Do the names predict behaviour?** Can you tell what each function returns from its name alone?
- [ ] **Do quantities carry units?** Any bare `height`, `timeout`, `size`, `duration` in the diff?
- [ ] **Are reserved words and builtins avoided,** rather than worked around with underscores?
- [ ] Would a new team member understand this in six months?
- [ ] Is anything here a one-way door that deserves an ADR?

### Before a production release

- [ ] CI green on `main`; no open Dependabot security alerts of high severity
- [ ] CHANGELOG and version updated
- [ ] Migrations tested against production-shaped data
- [ ] Rollback plan written down
- [ ] Monitoring and alerting cover the new behaviour
- [ ] Runbook updated
- [ ] Annotated tag pushed and GitHub Release published with edited notes
- [ ] Archival DOI minted (for citable software) and README badge current

---

## 12. Exceptions and amendments

Standards that cannot be followed are documented, not ignored. Record the deviation in the repository (`docs/decisions/`) with the reason and, where relevant, the conditions under which it should be revisited.

Proposals to change this guide are raised as a pull request against this document, with the rationale in the description. Changes are adopted once agreed by the technical leads across participating nodes.
