"""Pure pyembroidery logic (no Apify): read a machine-embroidery file, report stats, convert."""
import os
import tempfile

import pyembroidery as pe

READ_EXT = sorted({f["extension"] for f in pe.supported_formats() if f.get("reader") and f.get("category") == "embroidery"})
WRITE_EXT = ["dst", "pes", "jef", "exp", "vp3", "xxx", "u01", "pec"]

# Typical domestic/commercial averages; reported as an estimate only.
STITCHES_PER_MIN = 700
SECONDS_PER_COLOR_CHANGE = 15
SECONDS_PER_TRIM = 3


def read(data: bytes, ext: str) -> pe.EmbPattern:
    ext = ext.lower().lstrip(".")
    if ext not in READ_EXT:
        raise ValueError(f"unsupported file type .{ext}; supported: {', '.join(READ_EXT)}")
    with tempfile.TemporaryDirectory() as d:
        path = os.path.join(d, f"in.{ext}")
        with open(path, "wb") as fh:
            fh.write(data)
        pat = pe.read(path)
    if pat is None or not pat.stitches:
        raise ValueError("file could not be parsed or has no stitches")
    return pat


def stats(pat: pe.EmbPattern) -> dict:
    min_x, min_y, max_x, max_y = pat.extents()
    stitches = pat.count_stitch_commands(pe.STITCH)
    jumps = pat.count_stitch_commands(pe.JUMP)
    trims = pat.count_stitch_commands(pe.TRIM)
    changes = pat.count_color_changes()
    threads = []
    for t in pat.threadlist:
        threads.append({k: v for k, v in {
            "hex": t.hex_color(),
            "name": t.description,
            "brand": t.brand,
            "catalogNumber": t.catalog_number,
        }.items() if v})
    secs = stitches / STITCHES_PER_MIN * 60 + changes * SECONDS_PER_COLOR_CHANGE + trims * SECONDS_PER_TRIM
    return {
        "widthMm": round((max_x - min_x) / 10, 1),
        "heightMm": round((max_y - min_y) / 10, 1),
        "stitchCount": stitches,
        "jumpCount": jumps,
        "trimCount": trims,
        "colorChangeCount": changes,
        "colorCount": len(threads) or changes + 1,
        "threads": threads,
        "estimatedSewMinutes": round(secs / 60, 1),
    }


def write(pat: pe.EmbPattern, ext: str) -> bytes:
    """Write pattern to bytes in the given format (embroidery formats or png)."""
    with tempfile.TemporaryDirectory() as d:
        path = os.path.join(d, f"out.{ext}")
        settings = {"background": "#ffffff", "linewidth": 3} if ext == "png" else None
        if settings:
            pe.write(pat, path, settings)
        else:
            pe.write(pat, path)
        with open(path, "rb") as fh:
            return fh.read()


def ext_from(url: str) -> str:
    base = url.split("?")[0].split("#")[0].rstrip("/")
    name = os.path.basename(base)
    if "." in name:
        return name.rsplit(".", 1)[1].lower()
    return ""

