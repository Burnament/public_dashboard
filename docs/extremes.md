# How far can the models go?

Two independent simulation challenges: the largest newly burned footprint and the fastest bulk expansion. Scenarios may represent anywhere on Earth.

**Data status:** local-preview. [Source](https://burnament.github.io/analytics/scores/extremes.json) · [Import provenance](data/extremes-provenance.json).

!!! info "Simulation capability, separate from prediction"
    An extreme simulated result can reflect scenario choice or model error. These boards do not establish real-world risk or historical accuracy. Fixed horizons, ignition caps, reviewed scenarios and equal search/compute budgets are required before ranking.

## Largest simulated fire

| Rank | Model | Newly burned area (km²) | Candidate |
| ---: | --- | ---: | --- |
| — | Awaiting accepted runs and locked rules | — | — |

## Fastest simulated expansion

| Rank | Model | Equivalent-radius growth (m/s) | Candidate |
| ---: | --- | ---: | --- |
| — | Awaiting accepted runs and locked rules | — | — |

## What counts as fastest?

The score is the largest increase in equivalent burned radius, `sqrt(area / pi)`, over a fixed interval. It is a bulk expansion measure, not the fastest local head-fire velocity. Largest excludes the time-zero burned footprint and uses a common simulation horizon.

[Measurement and budgets](https://burnament.github.io/analytics/extremes/){ .md-button }
[Official rules](https://burnament.github.io/administration-/tournament-rules/){ .md-button }
[Download scores and provenance](data/extremes.json)
