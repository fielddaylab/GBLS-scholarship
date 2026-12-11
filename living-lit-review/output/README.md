# living-lit-review/output: the published review

- `manuscript.md`: the review text. Edit this file; every version is a git tag (`v0.1`, `v0.2`, ...).
- `changelog.md`: what changed in each version. Add an entry under "Unreleased" as you work.
- `provenance/sentences.csv`: one record per pipeline-added sentence (who/what wrote it, why, who audited).
- `index.md`, `provenance.md`: site pages.

Build locally: `pip install mkdocs-material mike mkdocs-print-site-plugin`, then `mkdocs serve` from the repo root.
Publishing: tag a version (`git tag -a v0.3 -m "..." && git push origin v0.3`); `.github/workflows/publish.yml` publishes it to GitHub Pages
under `/v0.3/` and moves `latest`. A weekly job tags nothing and publishes only if the text changed.
Setup still needed (one time, by Hermes): enable GitHub Pages from the `gh-pages` branch; enable Discussions and giscus; Zotero intake action.
