# Simple, fast and good

A useful model earns its complexity. Compare predictive skill alongside the parameters, compute and input data needed for the same task.

**Data status:** local-preview. [Analytics source](https://burnament.github.io/analytics/scores/efficiency.json) · [Import provenance](data/efficiency-provenance.json).

Separate boards reward smaller effective parameter inventories, faster measured execution and lower data requirements. These are configuration-level results; a familiar engine name does not imply a fixed cost.

!!! info "Awaiting comparable, reviewed runs"
    No eligible efficiency ranking is available. Missing counts, unmeasured costs and unavailable engines remain unknown. Native smoke tests do not enter the benchmark boards.

## Fewer active parameters

| Rank | Model | Effective scalar dimensions ↓ | Accepted accounting runs |
| ---: | --- | ---: | ---: |
| — | Awaiting reviewed runs | — | — |

## Fewer calibrated or learned parameters

| Rank | Model | Fitted scalar dimensions ↓ | Accepted accounting runs |
| ---: | --- | ---: | ---: |
| — | Awaiting reviewed runs | — | — |

## Less compute

| Rank | Model | CPU seconds ↓ | Accepted accounting runs |
| ---: | --- | ---: | ---: |
| — | Awaiting reviewed runs | — | — |

## Faster turnaround

| Rank | Model | Wall seconds ↓ | Accepted accounting runs |
| ---: | --- | ---: | ---: |
| — | Awaiting reviewed runs | — | — |

## Fewer datasets

| Rank | Model | Logical source/version count ↓ | Accepted accounting runs |
| ---: | --- | ---: | ---: |
| — | Awaiting reviewed runs | — | — |

## Less staged input data

| Rank | Model | Input bytes ↓ | Accepted accounting runs |
| ---: | --- | ---: | ---: |
| — | Awaiting reviewed runs | — | — |

## Inference gained per compute

| Rank | Model | Persistence-relative skill per CPU-hour ↑ | Accepted accounting runs |
| ---: | --- | ---: | ---: |
| — | Awaiting reviewed runs | — | — |

## Inference gained per data

| Rank | Model | Persistence-relative skill per staged-input GiB ↑ | Accepted accounting runs |
| ---: | --- | ---: | ---: |
| — | Awaiting reviewed runs | — | — |

## The efficiency frontier

A configuration is on the Pareto frontier when no evaluated alternative has at least as much historical skill with no more active parameters, CPU time and staged input bytes, and is strictly better on at least one dimension. This rewards simple, fast, accurate configurations without inventing one universal exchange rate between skill and cost.

| Model | On the frontier? | Historical skill vs persistence |
| --- | --- | ---: |
| ELMFIRE | — | — |
| FARSITE | — | — |
| FlamMap / MTT | — | — |
| W.I.S.E. | — | — |
| Spark | — | — |
| PHOENIX RapidFire | — | — |
| Cell2Fire | — | — |
| WRF-SFIRE | — | — |
| CAWFE | — | — |
| QUIC-Fire | — | — |
| FIRETEC | — | — |
| WFDS | — | — |

## Native setup tracker — unranked

These are different smoke workloads, not comparable benchmark entries. Declared parameter subsets do not establish total complexity.

| Model | Setup | Smoke CPU seconds | Declared scalars | Logical input bundles |
| --- | --- | ---: | ---: | ---: |
| elmfire | native-smoke-verified | 1.591 | 15 | 1 |
| farsite | native-smoke-verified | 0.0268 | 21 | 1 |
| flammap-mtt | build-or-platform-setup-needed | — | — | — |
| wise | blocked-platform-emulation | 0.4141 | 2 | 1 |
| spark | deferred-licensed | — | — | — |
| phoenix-rapidfire | deferred-licensed | — | — | — |
| cell2fire | native-smoke-verified | 0.07994 | 11 | 1 |
| wrf-sfire | native-smoke-verified | 10.46 | 284 | 1 |
| cawfe | deferred-licensed | — | — | — |
| quic-fire | deferred-licensed | — | — | — |
| firetec | deferred-licensed | — | — | — |
| wfds | native-component-smoke-verified | 4.931 | 4 | 1 |

## Read the costs correctly

Only complete matched event/replicate sets, reviewed inventories and compatible hardware receive ranks. Declared-only parameter lists cannot earn a simplicity rank. File tiles are grouped into logical datasets; staged input bytes are distinct from network bytes. Compute here is inference-only: preparation, calibration/training, GPU and remote-node costs require separate accounting.

The ROI columns are **predictive skill yield**, not financial return. Skill is area-error improvement relative to persistence, so negative yields remain negative. Zero or unknown denominators stay undefined. Dollar yield is only available in the export when a real compute-dollar cost is recorded. A tiny idealized smoke case cannot be compared with a historical landscape run.

[Full accounting policy](https://burnament.github.io/analytics/efficiency/){ .md-button }
[Download all run costs, ranks and provenance](data/efficiency.json)
