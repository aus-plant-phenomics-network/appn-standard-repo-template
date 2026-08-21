# {{REPO_NAME}}

<!--
  Structure follows APPN Coding Standards §3.2. Answer the questions in order.
  Delete every {{PLACEHOLDER}} and every HTML comment before your first commit.
-->

{{One to four sentences: what is this and why does it exist? No jargon. A reader
outside your node should understand the purpose from this paragraph alone.}}

## Status

**{{Active | Maintenance-only | Archived}}** — maintained by **{{node / team}}**.
Contact: **{{role-based address, e.g. data-platform@appn.org.au}}**
<!-- Never a personal email; people rotate, roles do not. -->

## Install

Requires **{{runtime and version, e.g. Python 3.12}}**.

```bash
git clone https://github.com/APPN/{{REPO_NAME}}.git
cd {{REPO_NAME}}
{{install command}}
```

## Run

The minimal command that does something useful:

```bash
{{run command with sample input}}
```

## Configure

| Variable | Required | Default | Purpose |
|---|---|---|---|
| `{{APPN_EXAMPLE_ENDPOINT}}` | Yes | — | {{Base URL of the upstream catalogue API}} |
| `{{APPN_EXAMPLE_TIMEOUT_SECONDS}}` | No | `30` | {{Per-request timeout}} |
| `{{LOG_LEVEL}}` | No | `INFO` | {{Logging verbosity}} |

Copy `.env.example` to `.env` and fill it in. `.env` is git-ignored and must
never be committed.

## Test

```bash
{{test command}}
```

## Deploy

{{Deployment command, or a link to docs/runbook.md.}}

## Licence and citation

Licensed under {{Apache-2.0 | MIT}} — see [LICENSE](LICENSE).

If you use this software in published work, please cite it using the metadata in
[CITATION.cff](CITATION.cff), or the "Cite this repository" button on GitHub.

---

<!--
  Sanity check before you delete this comment: could a new starter get this
  project running from this README alone, in under thirty minutes? If not, it is
  not finished (§3.2).
-->
