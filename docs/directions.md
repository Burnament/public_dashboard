# How Burnament works

## Start with the question

The central comparison asks how mapped perimeter changes with burned area:
`log(P/P₀) = σ log(A/A₀)`. Every fitted line passes through the origin; no y intercept
is estimated. We compare freely estimated slopes against ½ and ⅔ without choosing
or discarding cases to force either answer.

## Follow the evidence

1. Explore a [model's documentation](gallery.md), its assumptions and its integration status.
2. Administration defines and communicates a reviewed experiment, pins a worker and
   verifies the returned polygons, provenance and metrics.
3. Analytics evaluates accepted runs under a locked protocol, records exclusions,
   fits scaling exponents and estimates uncertainty across independent events.
4. This dashboard presents those exports on the [leaderboard](leaderboard.md), with
   timestamps and an explicit cached/unavailable state if upstreams cannot be refreshed.

The proximity rank measures distance from ½, not forecast accuracy or scientific quality.
Conditional geometric fit errors are separate. A known-shape control is a software
check; it is never a score for a fire simulator. No ranked results are fabricated to
fill the table.

## Find the right repository

| Work | Owner |
| --- | --- |
| Public directions, gallery, leaderboard presentation and AI transparency | [public_dashboard](https://github.com/Burnament/public_dashboard) |
| Orchestration, shared CI/CD, communication and quality oversight | [administration-](https://github.com/Burnament/administration-) |
| Scaling estimation, statistics, evaluation and score exports | [analytics](https://github.com/Burnament/analytics) |
| Simulator integration, native data and model-specific documentation | [Individual model repositories](gallery.md) |

Read the [full scoring method](https://burnament.github.io/analytics/scoring/) before
interpreting a rank. For contributing agents, start with the [agent hub](agents.md).
