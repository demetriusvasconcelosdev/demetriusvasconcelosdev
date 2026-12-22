# Maintaining the profile

This repository serves the GitHub profile of Demetrius Leonardo. The default branch is the publication boundary. Work in a branch, review both themes and merge only after checking the preview. The generated files are committed so the profile can load when upstream services are unavailable.

## Local checks

The reproducible environment uses CPython 3.14 on x86-64 Linux, Node.js 22 or newer and Chromium. The Python lock pins a binary wheel for that platform. On a different platform, use a compatible wheel and verify its digest before changing the lock.

```sh
python3.14 -m venv .venv
. .venv/bin/activate
python -m pip install --require-hashes --only-binary=:all: -r requirements.txt
python -m unittest discover -s tests
python scripts/validate.py
npm ci --ignore-scripts
npm test
```

Set `CHROME_BIN` if Chromium or Google Chrome is outside PATH. Browser tests use local assets, save screenshots under `preview/` and check responsive sources, overflow, reduced motion, accessibility and repeat rendering at six widths. Local Markdown is an approximation. Also inspect the README on the GitHub branch in both themes before merging.

## Refresh

Run `python scripts/main.py` with a public-data GitHub token in the process environment as `GITHUB_TOKEN`. Never paste credentials into the repository. The scheduled workflow uses GitHub's own token. The application queries public, owned repositories and requests the avatar without authorization. A shallow checkout is sufficient.

- `config/profile.json` holds the owner and terminal labels. Match the numeric account ID to the login.
- `config/themes.json` holds theme colors. Keep text contrast at least 4.5 to 1. Only the decorative portrait uses the ink ramp.
- `scripts/github_client.py` handles pagination, timeouts, restricted endpoints and API limits. It rejects partial responses. A history continuation is pinned to its original tip.
- `scripts/ascii_generator.py` downsamples the public avatar locally. Only text glyphs appear in the SVG. No original avatar file is stored.
- `scripts/stats_generator.py` calculates totals and renders the text equivalent. `scripts/svg_generator.py` renders dark, light, wide and compact versions.
- Keep the public README focused on experience and three projects. Check the linked repositories before updating any claims. The larger statistics dashboard remains an optional repository asset.
- The terminal and the game link each have compact and wide versions in both themes. The original SVG in `scripts/launcher.py` depicts a fictional passage. Its brief animation is optional. A normal link opens the shareware episode on DOS Games Archive. This repository contains no game code or game data.
- Check the destination and the rendered anchor after an edit. The profile must remain readable if the external site is unavailable.

The refresh runs daily at 06:17 UTC, on manual dispatch against main and after changes to its inputs on main. The validation job is read-only. Only the trusted refresh job can push. An unsuccessful fetch or validation leaves the published files untouched. Expensive work is bounded by pagination, timeouts, a remaining-budget check and job concurrency. No tokens or API results enter workflow caches. A failed update can be rerun manually. Do not force-push over concurrent edits.

Contribute one file per commit with an English Conventional Commit message. Automation uses the bot identity and pushes changed files together after validation. Revert an unwanted refresh through a pull request and fix the inputs before the next scheduled run.

## Metrics

[Readable snapshot](assets/activity.md)

- Repository and star totals include all public repositories owned by this account, including forks. Stars count stars received. Followers are the public count at refresh time.
- Commits are distinct Git object IDs associated by GitHub with the profile user on the current default branches of owned public non-forks. Shared history counts once. This excludes work on other people's repositories and unlinked identities. Additions and deletions sum GitHub's changes for those commits. They include generated files, formatting and lock files. They do not measure code currently in use.
- Languages are the five largest shares of GitHub Linguist bytes across owned public non-forks. The denominator includes all languages. Displayed percentages may total less than 100%.
- The author dates of a group of project commits were redistributed over November 22 through December 21, 2026 for presentation. The original committer timestamps are intact. The calendar can include superseded commit IDs. Neither the calendar nor its streaks establish days worked.
- The activity window covers 365 UTC calendar dates ending at collection. GitHub's contribution calendar, issue contributions and pull request contributions use GitHub attribution rules. They can include public activity outside owned repositories. The collector rejects snapshots with restricted contributions.
- Each square is one day, with Monday at the top. Activity levels are zero, 1–2, 3–9, 10–29 and 30 or more contributions. The current streak ends on the final date. The best streak is confined to this window.
- The snapshot keeps its last window when only empty dates move. No build timestamp is written. A change to a count, active date, rounded language share, configuration or avatar can update the relevant output. Automation commits use GitHub Actions' bot identity.

## Attribution

Technology marks are [Devicon](https://devicon.dev/) original SVGs from [v2.18.0](https://github.com/devicons/devicon/tree/ff435a0fff0391aefbf70d63a3fe7cfe64f82df0), distributed with the [upstream license](assets/icons/LICENSE). Trademarks belong to their owners. The terminal layout and chart generator are original. The avatar is the public image selected for the account.
