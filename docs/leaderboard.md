# The scaling leaderboards

One shared geometric question, tested across different fire models.

**Data status:** Local preview / publication pending. Last successful fetch: not yet fetched from the published source.

[Authoritative source](https://burnament.github.io/analytics/scores/report.json) · [Snapshot provenance](data/provenance.json).


All regressions pass through the origin: **log(P/P₀) = σ log(A/A₀)**, with
**intercept exactly zero**. Analytics calculates the estimates; this page
presents its exported record without refitting.

Separate boards rank closeness to **½** and **⅔**, with the smallest distance first.
Both use the same exponent estimates and eligibility rules. These are proximity
rankings, not accuracy rankings or proof of a universal exponent.

!!! info "Awaiting verified model runs"
    There are no eligible ranked model results in this snapshot. The evaluation
    engine and known-shape controls are ready; synthetic examples are not entered
    as real model scores. Empty cells mean no estimate, never zero.

## Closest to ½

Ranked by **|σ − ½|**.

| Rank | Model documentation | Exponent σ | Event interval | Distance to ½ | Status |
| ---: | --- | ---: | --- | ---: | --- |
| — | [CAWFE](https://burnament.github.io/cawfe/) | — | — | — | no-results |
| — | [Cell2Fire](https://burnament.github.io/cell2fire/) | — | — | — | no-results |
| — | [ELMFIRE](https://burnament.github.io/elmfire/) | — | — | — | no-results |
| — | [FARSITE](https://burnament.github.io/farsite/) | — | — | — | no-results |
| — | [FIRETEC](https://burnament.github.io/firetec/) | — | — | — | no-results |
| — | [FlamMap / MTT](https://burnament.github.io/flammap-mtt/) | — | — | — | no-results |
| — | [PHOENIX RapidFire](https://burnament.github.io/phoenix-rapidfire/) | — | — | — | no-results |
| — | [QUIC-Fire](https://burnament.github.io/quic-fire/) | — | — | — | no-results |
| — | [Spark](https://burnament.github.io/spark/) | — | — | — | no-results |
| — | [W.I.S.E.](https://burnament.github.io/wise/) | — | — | — | no-results |
| — | [WFDS](https://burnament.github.io/wfds/) | — | — | — | no-results |
| — | [WRF-SFIRE](https://burnament.github.io/wrf-sfire/) | — | — | — | no-results |

## Closest to ⅔

Ranked by **|σ − ⅔|**.

| Rank | Model documentation | Exponent σ | Event interval | Distance to ⅔ | Status |
| ---: | --- | ---: | --- | ---: | --- |
| — | [CAWFE](https://burnament.github.io/cawfe/) | — | — | — | no-results |
| — | [Cell2Fire](https://burnament.github.io/cell2fire/) | — | — | — | no-results |
| — | [ELMFIRE](https://burnament.github.io/elmfire/) | — | — | — | no-results |
| — | [FARSITE](https://burnament.github.io/farsite/) | — | — | — | no-results |
| — | [FIRETEC](https://burnament.github.io/firetec/) | — | — | — | no-results |
| — | [FlamMap / MTT](https://burnament.github.io/flammap-mtt/) | — | — | — | no-results |
| — | [PHOENIX RapidFire](https://burnament.github.io/phoenix-rapidfire/) | — | — | — | no-results |
| — | [QUIC-Fire](https://burnament.github.io/quic-fire/) | — | — | — | no-results |
| — | [Spark](https://burnament.github.io/spark/) | — | — | — | no-results |
| — | [W.I.S.E.](https://burnament.github.io/wise/) | — | — | — | no-results |
| — | [WFDS](https://burnament.github.io/wfds/) | — | — | — | no-results |
| — | [WRF-SFIRE](https://burnament.github.io/wrf-sfire/) | — | — | — | no-results |


## Perimeter against area

![Anchored log-log trajectories with ½ and ⅔ reference slopes](assets/scaling-loglog.svg)

This figure comes from the same analytics snapshot as both tables. An empty record shows reference lines only; no traces are invented.


## Read the result, not just the rank

Intervals resample whole independent events, preserving nested stochastic
replicates. A model must complete the entire scheduled campaign to rank.
Analytics also reports chronological conditional perimeter-prediction errors
for free, ½ and ⅔ slopes, exclusions, anchors and paired comparisons.
Interval overlap with a reference is not an equivalence test. These geometric
scores do not establish forecast accuracy, fireline dynamics or metabolism.

[Full scoring method](https://burnament.github.io/analytics/scoring/){ .md-button }
[Technical evaluation record](https://burnament.github.io/analytics/leaderboard/){ .md-button }

[Download this score snapshot](data/scores.json). [Explore all models](gallery.md).
