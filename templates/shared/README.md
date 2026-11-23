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
git clone https://github.com/aus-plant-phenomics-network/{{REPO_NAME}}.git
cd {{REPO_NAME}}
{{install command}}
```

## Run

The minimal command that does something useful:

```bash
{{run command with sample input}}
```

## Configure

Settings live in `config/config.yaml` (committed, no secrets). Any key can be
overridden from the environment as `{{APPN_EXAMPLE}}__<SECTION>__<KEY>`;
secrets come from the environment only.

| Variable | Required | Default | Purpose |
|---|---|---|---|
| `{{APPN_EXAMPLE__UPSTREAM__API_TOKEN}}` | Yes | — | {{Bearer token for the upstream API. Secret}} |
| `{{APPN_EXAMPLE_CONFIG}}` | No | `config/config.yaml` | {{Config file to load}} |
| `{{APPN_EXAMPLE__APP__LOG_LEVEL}}` | No | `INFO` | {{Logging verbosity}} |
| `{{APPN_EXAMPLE__APP__LOG_FORMAT}}` | No | `json` | {{`json` for log aggregation, `text` for local reading}} |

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
