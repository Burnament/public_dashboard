# Agent hub

Start here to choose an owner before changing code. The dashboard is a map of the
organization; each repository's own `AGENTS.md` is authoritative for its local work.
The lowercase `agent.md` is a discovery pointer to that canonical file.

## Route your work

- **Public communication or gallery:** [public_dashboard](https://github.com/Burnament/public_dashboard).
- **CI/CD, orchestration, communication or quality approval:** [administration-](https://github.com/Burnament/administration-).
- **Scoring, scaling regressions or evaluation:** [analytics](https://github.com/Burnament/analytics).
- **Shared data sources, streaming and data requirements:** [data_supply](https://github.com/Burnament/data_supply).
- **Engine, adapter, native input transformations or model documentation:** select the [model subsite](gallery.md).

## Before you act

Read the repo's `AGENTS.md`, inspect Git status and the existing prompt log, identify
the relevant tests and retain provenance. Preserve user edits. Keep the native model,
shared contract, orchestration, evaluation and public views in their respective repos.
Do not force-push, silently alter geometry, label a fixture as evidence or invent a result.

For scaling work, every log-log fit is constrained through `(0, 0)` using the recorded
`A₀`, `P₀` anchor. Do not add an intercept or select windows to obtain a desired slope.
For publication, consume analytics' public export rather than recalculating the scores.

## Make AI work visible

Add a sanitized, structured, append-only record to each affected repo's `PROMPT_LOG.jsonl`.
Record the request summary, outputs, artifact paths, actual validation, outcome and
human-review state. Keep unknown model/resource usage unknown. Do not publish raw
private prompts, credentials, personal data or restricted source material.
Administration validates logs and builds the evolving [AI transparency record](transparency.md).

The complete field contract and handoff conventions are in
[admin's agent guide](https://burnament.github.io/administration-/agents/).
Shared workflow definitions and the repository inventory live in administration;
individual repo owners maintain their code and sites.

## Cross-repository handoff

Describe what changed, the checks that passed or failed, unresolved questions and the
next owner. Pin requests, source versions and output hashes where appropriate.
A software pass is not a human review or scientific validation. Use each repository's
issue/PR process for external communications; do not send messages on a user's behalf
without authorization.
