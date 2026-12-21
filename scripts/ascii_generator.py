"""Build an ASCII portrait using local image pixels and a fixed palette."""

from io import BytesIO

from PIL import Image, ImageOps


def portrait(
    raw: bytes, width: int = 92, height: int = 48
) -> list[list[tuple[int, str]]]:
    with Image.open(BytesIO(raw), formats=["JPEG", "PNG", "WEBP"]) as src:
        if max(src.size) > 2048 or min(src.size) < 32:
            raise ValueError("Invalid avatar dimensions")
        sample = (
            ImageOps.exif_transpose(src)
            .convert("RGB")
            .resize((width, height), Image.Resampling.LANCZOS)
        )
    pixels = sample.load()
    result = []
    for y in range(height):
        row = []
        for x in range(width):
            r, g, b = pixels[x, y]
            v = int(0.32 * r + 0.5 * g + 0.18 * b)
            density = min(1, (v / 245) ** 0.6)
            level = min(5, int(6 * density))
            shade = min(12, int(12 * density))
            ramp = (
                " ",
                ".",
                ".",
                ":",
                ":;",
                "i!",
                "vo",
                "x+",
                "s*",
                "X%",
                "8#",
                "W@",
                "@",
            )
            pool = ramp[shade]
            glyph = pool[(x * 13 + y * 7 + x * y) % len(pool)]
            if b > r * 1.3 and b > 60:
                level = 1 if v < 50 else 2
                glyph = ":;+x"[min(3, int(v / 26))]
            if r > 1.5 * b and r > 1.6 * g and r > 42:
                level = 6
            if v > 185 and (x + y) % 4 == 0:
                level = 7
            row.append((level, glyph))
        result.append(row)
    return result
