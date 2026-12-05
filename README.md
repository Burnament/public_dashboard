# Burnament public dashboard

The public front door: glossy project introduction, model-site gallery, directions,
leaderboard presentation, agent onboarding and AI transparency.

Scientific evaluation stays in `Burnament/analytics`; orchestration, shared CI/CD and
quality oversight stay in `Burnament/administration-`. Every model manages its own site.

```sh
pip install -e '.[dev,elmfire]'
python automation/import_public.py          # reproducible cached preview
python automation/import_public.py --refresh # explicitly fetch public exports
pytest
mkdocs build --strict
mkdocs serve
```

`automation/import_public.py` imports and validates public score/transparency JSON.
It never refits scaling exponents. Fetch failures retain a visibly cached snapshot;
unknown results stay empty. `docs/data/provenance.json` records upstream URLs, hashes
and retrieval status. Admin-owned reusable workflows build and deploy the repo's Pages
site; no external hosting or secret is required for its public feeds.

The hero and model-gallery imagery are labeled AI-generated conceptual art. They are
not observations or simulator outputs; see `docs/assets/README.md` and `hero-prompt.txt`.
Read `AGENTS.md`, `agent.md` and `PROMPT_LOG.jsonl` before contributing.

The [benchmark tracks page](docs/benchmark.md) presents a separate historical sequence scorecard from analytics, including persistence skill and retrospective developmental diagnostics. Failed fetches retain visibly cached evidence.
