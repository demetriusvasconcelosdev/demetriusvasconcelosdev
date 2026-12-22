import sys
import unittest
from datetime import date, timedelta
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from urllib.error import HTTPError
from urllib.request import Request
from xml.etree import ElementTree as ET

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import github_client as client
import main
from ascii_generator import portrait
from stats_generator import readable, streak, summarize
from validate import check_svg


def fixture():
    days = [
        {
            "date": str(date(2025, 1, 1) + timedelta(days=i)),
            "contributionCount": int(i in (0, 5, 6, 364)),
        }
        for i in range(365)
    ]
    user = {
        "databaseId": 1,
        "id": "abc",
        "followers": {"totalCount": 4},
        "contributionsCollection": {
            "restrictedContributionsCount": 0,
            "totalIssueContributions": 2,
            "totalPullRequestContributions": 1,
            "contributionCalendar": {
                "weeks": [{"contributionDays": days}],
                "totalContributions": 4,
            },
        },
    }
    repo = {
        "name": "demo",
        "isFork": False,
        "languages": {"totalCount": 1, "edges": [{"size": 80, "node": {"name": "Go"}}]},
        "stargazerCount": 2,
        "changes": [{"oid": "abc", "additions": 5, "deletions": 1}],
    }
    return user, repo


def sample():
    image = Image.new("RGB", (64, 64), "black")
    image.paste("white", (12, 12, 45, 45))
    f = BytesIO()
    image.save(f, format="PNG")
    return f.getvalue()


class PublicApi(unittest.TestCase):
    def test_pages_and_tip_pinning(self):
        u, r = fixture()

        def info(flag):
            return {"hasNextPage": flag, "endCursor": "cursor"}

        def fetch(q, **args):
            if q == client.BASE:
                return {"user": u}
            if q == client.MORE:
                self.assertEqual(args["oid"], "tip")
                return {
                    "repository": {
                        "isPrivate": False,
                        "object": {
                            "history": {
                                "totalCount": 2,
                                "nodes": [
                                    {"oid": "def", "additions": 4, "deletions": 1}
                                ],
                                "pageInfo": info(False),
                            }
                        },
                    }
                }
            first = args["cursor"] is None
            repo = (
                dict(
                    r,
                    defaultBranchRef={
                        "target": {
                            "oid": "tip",
                            "history": {
                                "nodes": r["changes"],
                                "totalCount": 2,
                                "pageInfo": info(True),
                            },
                        }
                    },
                )
                if first
                else dict(r, name="empty", defaultBranchRef=None)
            )
            return {
                "user": {
                    "repositories": {
                        "totalCount": 2,
                        "pageInfo": info(first),
                        "nodes": [repo],
                    }
                }
            }

        data = client.collect({"login": "public", "account_id": 1}, fetch)
        self.assertEqual(summarize(*data)["additions"], 9)

    def test_rate_limit_stops_calls(self):
        with patch("github_client.build_opener") as opener:
            opener.return_value.open.side_effect = HTTPError(
                "https://api.github.com", 429, "limit", {}, None
            )
            with self.assertRaisesRegex(RuntimeError, "rate limited"):
                client.download(Request("https://api.github.com"), 100)
            opener.return_value.open.assert_called_once()

    def test_partial_graphql_error(self):
        with (
            patch.dict("os.environ", GITHUB_TOKEN="example"),
            patch("github_client.download", return_value=b'{"errors":[{}],"data":{}}'),
            self.assertRaises(RuntimeError),
        ):
            client.graphql("query")

    def test_reject_other_identity(self):
        with self.assertRaises(ValueError):
            client.collect(
                {"login": "wrong", "account_id": 2},
                lambda *a, **kw: {"user": fixture()[0]},
            )


class Metrics(unittest.TestCase):
    def test_deduplicate_and_exclude_forks(self):
        user, repo = fixture()
        result = summarize(
            user, [repo, dict(repo, name="copy"), dict(repo, isFork=True, name="fork")]
        )
        self.assertEqual(
            (result["repos"], result["stars"], result["commits"], result["additions"]),
            (3, 6, 1, 5),
        )
        self.assertEqual(result["languages"], [("Go", 100)])
        self.assertEqual(
            (result["active"], result["best"], result["current"]), (4, 2, 1)
        )

    def test_empty_streak(self):
        self.assertEqual(streak([0, 0, 0]), (0, 0))
        self.assertEqual(streak([1, 2, 0, 1]), (1, 2))

    def test_private_data_is_rejected(self):
        user, r = fixture()
        user["contributionsCollection"]["restrictedContributionsCount"] = 1
        with self.assertRaises(ValueError):
            summarize(user, [r])

    def test_calendar_gap(self):
        u, r = fixture()
        u["contributionsCollection"]["contributionCalendar"]["weeks"][0][
            "contributionDays"
        ][1]["date"] = "2020-01-01"
        with self.assertRaises(ValueError):
            summarize(u, [r])

    def test_stable_window(self):
        u, r = fixture()
        s = summarize(u, [r])
        s.update(daily=[0] * 365)
        with TemporaryDirectory() as tmp:
            f = Path(tmp) / "activity.md"
            f.write_text(readable(s))
            next_day = dict(
                s,
                start=s["start"] + timedelta(days=1),
                end=s["end"] + timedelta(days=1),
            )
            self.assertEqual(main.preserve_window(next_day, f), s)
            changed = dict(next_day, stars=35)
            self.assertEqual(main.preserve_window(changed, f), changed)


class Assets(unittest.TestCase):
    def test_ascii_levels(self):
        grid = portrait(sample(), 30, 18)
        self.assertEqual((len(grid), len(grid[0])), (18, 30))
        self.assertNotEqual(grid[0][0], grid[9][15])
        self.assertTrue(all(c.isascii() for row in grid for _, c in row))

    def test_invalid_image(self):
        with self.assertRaises(OSError):
            portrait(b"not an image")

    def test_generation_and_escaping(self):
        u, r = fixture()
        r["languages"]["edges"][0]["node"]["name"] = "<script>&"
        result = summarize(u, [r])
        out = main.build(
            main.config("profile"), main.config("themes"), result, sample()
        )
        self.assertEqual(len(out), 17)
        for name, doc in out.items():
            if name.startswith("svg/terminal"):
                self.assertNotIn("Commits", doc)
                self.assertNotIn("Contrib.", doc)
            if name.startswith("svg/launch"):
                self.assertIn("Play DOOM", doc)
                self.assertIn("prefers-reduced-motion", doc)
                self.assertNotIn("https://", doc)
                self.assertEqual("animation:advance" in doc, "still" not in name)
        with TemporaryDirectory() as temp:
            root = Path(temp)
            main.publish(out, root)
            first = {p: p.stat().st_mtime_ns for p in root.rglob("*.svg")}
            for svg in first:
                check_svg(svg)
                self.assertNotIn("<script>", svg.read_text())
                self.assertEqual(ET.parse(svg).getroot().get("role"), "img")
            main.publish(out, root)
            self.assertEqual(first, {p: p.stat().st_mtime_ns for p in first})

    def test_no_publication_on_failure(self):
        with (
            patch("main.collect", side_effect=RuntimeError("offline")),
            patch("main.publish") as write,
        ):
            with self.assertRaises(RuntimeError):
                main.main()
            write.assert_not_called()

    def test_unsafe_svg(self):
        with TemporaryDirectory() as temp:
            p = Path(temp) / "sample.svg"
            p.write_text('<svg onload="alert(1)"/>')
            with self.assertRaises(ValueError):
                check_svg(p)


if __name__ == "__main__":
    unittest.main()
