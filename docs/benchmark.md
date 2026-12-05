# Beyond the final perimeter

Compare geometry, historical growth and developmental shape as separate capabilities.

<div class="benchmark-cards" markdown="1">

<div markdown="1">

### 01 · Scaling

**½ versus ⅔.** The primary benchmark tests perimeter against area in anchored log coordinates. [Explore scaling scores](leaderboard.md).

</div>

<div markdown="1">

### 02 · Historical skill

**Right place, right time.** Exact dated footprints test spatial overlap, burned area and growth against observations and persistence.

</div>

<div markdown="1">

### 03 · Development

**How growth unfolds.** A normalized cumulative-area diagnostic compares developmental allocation. Learned embedding tests remain planned.

</div>

</div>

**Historical data status:** local-preview. [Source](https://burnament.github.io/analytics/scores/historical.json) · [Import provenance](data/historical-provenance.json).

!!! info "Historical evaluation is awaiting evidence"
    No accepted historical model predictions are available in this snapshot. Software controls are not model results.

| Model | Complete events | IoU ↑ | Relative area error ↓ | Skill vs persistence ↑ | Development error ↓ | Status |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| ELMFIRE | 0/0 | — | — | — | — | incomplete |
| FARSITE | 0/0 | — | — | — | — | incomplete |
| FlamMap / MTT | 0/0 | — | — | — | — | incomplete |
| W.I.S.E. | 0/0 | — | — | — | — | incomplete |
| Spark | 0/0 | — | — | — | — | incomplete |
| PHOENIX RapidFire | 0/0 | — | — | — | — | incomplete |
| Cell2Fire | 0/0 | — | — | — | — | incomplete |
| WRF-SFIRE | 0/0 | — | — | — | — | incomplete |
| CAWFE | 0/0 | — | — | — | — | incomplete |
| QUIC-Fire | 0/0 | — | — | — | — | incomplete |
| FIRETEC | 0/0 | — | — | — | — | incomplete |
| WFDS | 0/0 | — | — | — | — | incomplete |

## What the numbers mean

IoU is footprint intersection divided by union: 1 is exact overlap. Relative area error is zero for exact area. Positive persistence skill beats holding the observed cutoff footprint fixed; negative skill is worse. Undefined metrics stay blank. Event intervals and increment errors are in the [downloadable record](data/historical.json). Incomplete models are descriptive.

Observed-weather hindcasts use retrospective forcing; forecast-weather runs still require an information-availability audit before operational claims. No temporal gaps are filled. Normalized development uses each fire’s final area and is retrospective, never a forecast input.

## Improvement without a single winner

Compare engine versions on identical events, inputs and observation rules. Scaling behavior, historical skill, coverage and computational cost answer different questions. There is no combined quality rank.

[Benchmark design and research sources](https://burnament.github.io/analytics/benchmark/){ .md-button }
[Data curation inventory](https://burnament.github.io/administration-/data-curation/){ .md-button }
