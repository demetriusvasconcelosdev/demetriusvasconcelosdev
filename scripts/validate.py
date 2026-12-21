"""Offline checks for the README, relative targets and all SVG documents."""

import re
from pathlib import Path
from urllib.parse import urlsplit
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]


def check_svg(path: Path):
    data = path.read_text(encoding="utf8")
    if re.search(
        r"<!DOCTYPE|<!ENTITY|javascript:|@import|url\(\s*[^#]", data, re.IGNORECASE
    ):
        raise ValueError(f"Unsupported SVG reference in {path.name}")
    svg = ET.fromstring(data)
    for e in svg.iter():
        tag = e.tag.rsplit("}", 1)[-1].lower()
        if tag in {"script", "foreignobject", "iframe", "image", "a"}:
            raise ValueError(tag)
        for key, value in e.attrib.items():
            attr = key.rsplit("}", 1)[-1].lower()
            if attr.startswith("on") or (
                attr in {"href", "src"} and not value.startswith("#")
            ):
                raise ValueError(attr)
    if path.parent.name == "svg":
        for tag in ["title", "desc"]:
            if not svg.findtext("{http://www.w3.org/2000/svg}" + tag):
                raise ValueError("Missing SVG " + tag)


def check_markdown(file: Path):
    raw = file.read_text(encoding="utf8")
    if not raw.startswith("# ") or raw.count("```") % 2:
        raise ValueError(file.name)
    for target in re.findall(r'(?:srcset="|src="|\]\()([^"\s)]+)', raw):
        url = urlsplit(target)
        if url.scheme:
            if url.scheme != "https":
                raise ValueError(target)
            continue
        path = (file.parent / url.path).resolve() if url.path else file
        if not path.is_relative_to(ROOT) or not path.exists():
            raise ValueError(target)
        if url.fragment and path.suffix == ".md":
            headings = re.findall(
                r"^#+ (.+)$", path.read_text(encoding="utf8"), re.MULTILINE
            )
            if url.fragment not in {h.lower().replace(" ", "-") for h in headings}:
                raise ValueError(target)
    for tag in re.findall("<img[^>]*>", raw):
        if 'alt="' not in tag:
            raise ValueError("Missing alternative text")
    if raw.count("<details>") != raw.count("</details>"):
        raise ValueError("Unclosed details")


def main():
    for p in ROOT.glob("assets/**/*.svg"):
        check_svg(p)
    for p in [
        ROOT / "README.md",
        ROOT / "CONTRIBUTING.md",
        ROOT / "assets/activity.md",
    ]:
        check_markdown(p)
    print("Verified Markdown links and SVG structure")


if __name__ == "__main__":
    main()
