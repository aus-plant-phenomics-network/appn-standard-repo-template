# Licences

Default for APPN code is **Apache-2.0** or **MIT** (§3.10). Confirm with the
project lead before choosing — a partner agreement, funding condition or
dependency licence may force the decision.

Copy exactly one of these to the repository root as `LICENSE`:

```bash
cp licenses/LICENSE-Apache-2.0 LICENSE   # then delete the licenses/ directory
# or
cp licenses/LICENSE-MIT LICENSE
```

**Do not paraphrase the text.** GitHub's dependency graph and licence detection
match against the standard wording; an edited licence is detected as "Other"
and silently loses you the badge, the API metadata and the SPDX identifier.

## Apache-2.0

The file here is the verbatim text from <https://www.apache.org/licenses/LICENSE-2.0.txt>,
including the "APPENDIX: How to apply the Apache License to your work" section.
Leave the appendix in place; it is part of the standard text.

For the per-file header (§3.10), use the short form:

```python
# Copyright {{YYYY}} Australian Plant Phenomics Network
# SPDX-License-Identifier: Apache-2.0
```

## MIT

Fill in the copyright year and holder in `LICENSE-MIT` before copying. The
holder is normally "Australian Plant Phenomics Network" rather than an
individual — check with the project lead if a partner institution has a claim.

Per-file header:

```python
# Copyright (c) {{YYYY}} Australian Plant Phenomics Network
# SPDX-License-Identifier: MIT
```

## Third-party code

Code copied into this repository keeps its original licence and attribution.
Record it in `NOTICE` or `THIRD-PARTY.md` at the root, listing the source, the
licence and the files affected.
