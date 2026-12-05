!!! note "Inherited technical starter documentation"
    The public dashboard presents the project. Use [directions](directions.md)
    and the linked model/admin/analytics sites for current responsibilities.

# Data, cloud and maintenance

## Inputs and lake

Use `data/` for ignored local staging; retain small provenance manifests in Git.
Prefer STAC discovery and window/range reads through suitable tools such as rasterio,
xarray or GDAL. Record asset versions, subset extent, transformations, access method,
format, licenses and required citations. No downloader or external data ingestion runs
implicitly in this template. Keep credentials and expiring signed URLs out of manifests.

`infra/README.md` defines provider-neutral execution and immutable lake conventions.
A lake bundle links every perimeter to inputs, parameters, code, runtime and hardware.
Use a completion marker after upload/checksum verification; the aggregator should ignore
partial runs, deduplicate keys and reject unknown schema versions. Retain original bundles
when creating Parquet/GeoParquet catalogs. Catalog publication and storage infrastructure
are integration work, not running services supplied by this template.

## CI and delivery

Pull requests and manual checks use the administration-owned quality workflow. Main-branch Pages builds run the repository tests, prompt-log validation and rule-copy checks before deployment. These are complementary gates rather than two full push-triggered test runs. Model contract containers use the shared smoke definition; analytics/dashboard container checks are manual. Container smoke is not native engine validation.

Require the CI checks in branch protection. Enable dependency review/security alerts,
restrict Actions permissions, and choose release/image signing and vulnerability scanning
policies for the organization. The template does not assert regulatory compliance or
license clearance. Review engine and dataset terms before redistribution.

Keep production dependencies and image digests locked for each experiment. Current
bounded dependency ranges ease template maintenance; they are not an environment lock.
Before a campaign, archive an exact dependency lock, image digest and engine configuration.
Use repository environments and OIDC for cloud publication; never expose credentials to
untrusted pull request code. Registry publication is deliberately not configured until
an organization registry and release policy are selected.

## Testing without excess machinery

Shared tests cover manifest rejection, geometry validity, metre CRS, time keys,
known square/hole metrics, bundle preservation and CLI execution. Model repositories add
small adapter unit tests and one tiny deterministic engine smoke test when licensing and
runtime permit. Keep expensive full ensembles outside PR CI; retain run logs and compare
selected regression cases on release or scheduled cloud jobs.

No live cloud, upload, engine or observed-fire accuracy tests are included. Document each
adapter's coverage and known gaps on its project site. A high shared-tool coverage number
does not describe simulator coverage.

## Updating derived repositories

Review upstream changes on a branch and open a normal tested PR. Do not automatically
merge unrelated template histories or overwrite model configuration. The inherited
fetch-template workflow now prints this guidance instead of pushing merges. Record
adopted template/contract versions and meaningful deviations in the changelog.

## Website

Run `mkdocs serve` locally and `mkdocs build --strict` before merging. Enable GitHub
Pages once (Settings → Pages → GitHub Actions). Set site identity in `mkdocs.yml` for
each model. The dashboard uses a white paper texture, system serif/sans fonts, fine rules and small vector accents. The main page is rendered from the existing analytics snapshots by `automation/site_hooks.py`; no browser script is needed to read its figures or results. The hook emits `data/live.json` as a build-only file, not another maintained source dataset. Retained historical artwork is not loaded by the current homepage or model gallery.

### Live figures and result updates

`assets/dashboard.js` polls the four public analytics exports every 60 seconds while the overview is visible: scaling `scores/report.json`, historical `scores/historical.json`, efficiency `scores/efficiency.json` and capability `scores/extremes.json`. Each is owned by analytics. Schema/finite-value checks and an inert SVG allowlist run before presentation; the browser never fits regressions or assigns ranks. Each competition has its own source/retrieval note.

Updates replace only result/figure regions. Tabs support keyboard navigation, focus remains in place, and users can pause/resume or refresh. Requests have an eight-second timeout, polling pauses in background tabs, failures keep the last good view and the status reports partial publication. Published files and CDN caches can lag; this is polling, not a push or guaranteed instantaneous delivery. Reduced-motion preferences disable decorative drift and update animation. Without JavaScript all four competition summaries remain visible in the initial HTML.

The publication chain remains administration → analytics exports → dashboard. CI imports cached source snapshots for static detail pages; an open overview can see newly published analytics without another dashboard deployment. No deployment or missing upstream endpoint is manufactured by the browser. Validate new feeds and pipeline access before announcing a live campaign.

### Search and sharing

The site uses descriptive page titles and descriptions, canonical URLs from MkDocs, a generated sitemap, Open Graph/Twitter metadata, a local 1200×630 PNG share image and modest WebSite JSON-LD. The structured description reflects visible content; no unsupported Dataset license, scientific validation or rich-result guarantee is claimed. Keeping core content in initial HTML follows [Google's JavaScript SEO guidance](https://developers.google.com/search/docs/crawling-indexing/javascript/javascript-seo-basics). [Structured-data guidance](https://developers.google.com/search/docs/appearance/structured-data/intro-structured-data) and [sitemap guidance](https://developers.google.com/search/docs/crawling-indexing/sitemaps/build-sitemap) inform the metadata, not a promise of rankings.

GitHub project Pages lives under `/public_dashboard/`. The project-level `robots.txt` documents the sitemap but cannot control the host-root `robots.txt`; root crawl policy and Search Console ownership are deployment/operator matters. After publishing, verify canonical/sitemap URLs, crawlability and share previews on the actual domain. No credentials, analytics trackers, third-party fonts or new runtime chart libraries are introduced.

## Tournament authority

Experiment direction and returned-bundle acceptance belong in the independent admin
repository. This worker receives pinned versioned requests and returns named artifacts;
see [coordination](coordination.md). Do not make this repository's schema edits the
unreviewed organization default. The historical arrival importer is documented
[separately](elmfire-import.md); existing proposal files remain the provenance source.
