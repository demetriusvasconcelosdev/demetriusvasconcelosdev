"""Refresh all profile assets after validating the complete batch."""

import json
import logging
from pathlib import Path
from tempfile import TemporaryDirectory

from github_client import avatar, collect
from launcher import launcher
from stats_generator import readable, summarize
from svg_generator import dashboard, terminal

logger = logging.getLogger(__name__)
ROOT = Path(__file__).resolve().parents[1]


def build(profile, themes, stats, raw):
    output = {}
    for mode in ("dark", "light"):
        for compact in (False, True):
            suffix = ("-compact" if compact else "") + "-" + mode + ".svg"
            output["svg/terminal" + suffix] = terminal(
                profile, themes[mode], raw, compact
            )
            output["svg/launch" + suffix] = launcher(themes[mode], compact)
            output["svg/launch-still" + suffix] = launcher(
                themes[mode], compact, motion=False
            )
            output["svg/activity" + suffix] = dashboard(themes[mode], stats, compact)
    output["activity.md"] = readable(stats)
    return output


def publish(output: dict, folder: Path):
    folder.mkdir(exist_ok=True, parents=True)
    with TemporaryDirectory(dir=folder) as tmp:
        for name, data in output.items():
            if name != "activity.md" and (
                Path(name).parent != Path("svg") or not name.endswith(".svg")
            ):
                raise ValueError("Invalid output path")
            (Path(tmp) / name).parent.mkdir(exist_ok=True)
            (Path(tmp) / name).write_text(data, encoding="utf8")
        for name, data in output.items():
            current = folder / name
            current.parent.mkdir(exist_ok=True)
            if not current.exists() or current.read_text(encoding="utf8") != data:
                (Path(tmp) / name).replace(current)
                logger.info("Updated %s", name)


def config(name):
    return json.loads((ROOT / "config" / (name + ".json")).read_text(encoding="utf8"))


def preserve_window(stats: dict, previous: Path) -> dict:
    # Only shift the display window if the measured values actually changed.
    import re
    from datetime import date

    if not previous.exists():
        return stats
    old = previous.read_text(encoding="utf8")
    pattern = r"Calendar window from ([0-9-]+) through ([0-9-]+) UTC[.]"
    match = re.search(pattern, old)
    if not match or re.sub(pattern, "", old) != re.sub(pattern, "", readable(stats)):
        return stats
    start, end = map(date.fromisoformat, match.groups())
    daily = [0] * ((end - start).days + 1)
    if not 364 <= len(daily) <= 366 or end > stats["end"]:
        return stats
    for i, n in enumerate(stats["daily"]):
        if n:
            daily[(stats["start"] - start).days + i] = n
    return dict(stats, start=start, end=end, daily=daily)


def main():
    profile = config("profile")
    stats = summarize(*collect(profile))
    stats = preserve_window(stats, ROOT / "assets/activity.md")
    output = build(profile, config("themes"), stats, avatar(profile["account_id"]))
    publish(output, ROOT / "assets")
    logger.info("Checked %d public repositories", stats["repos"])


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    main()
