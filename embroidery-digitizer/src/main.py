"""Embroidery Digitizer actor: image URLs -> DST/PES/JEF/EXP/VP3 via the Temsor Stitch API."""
import os
import re
from urllib.parse import urlparse

import httpx
from apify import Actor

API = os.environ.get("STITCH_API_BASE", "https://stitchmylogo.com")
EVENT = "design-digitized"
MAX_BYTES = 15 * 1024 * 1024


def _slug(url: str, i: int) -> str:
    name = os.path.basename(urlparse(url).path) or f"image-{i}"
    name = re.sub(r"\.[A-Za-z0-9]+$", "", name)
    return f"{i:03d}-" + (re.sub(r"[^A-Za-z0-9_-]+", "-", name)[:40].strip("-") or "image")


async def _one(http: httpx.AsyncClient, store, i: int, url: str, inp: dict) -> dict:
    row = {"sourceUrl": url, "status": "failed"}
    img = await http.get(url, follow_redirects=True, timeout=60)
    img.raise_for_status()
    if len(img.content) > MAX_BYTES:
        raise ValueError("image larger than 15 MB")
    ctype = img.headers.get("content-type", "application/octet-stream").split(";")[0]
    params = {"width_mm": inp.get("widthMm", 90), "fabric": inp.get("fabric", "woven")}
    if inp.get("maxColors"):
        params["max_colors"] = inp["maxColors"]
    r = await http.post(f"{API}/v1/digitize", params=params,
                        files={"file": (os.path.basename(urlparse(url).path) or "image.png", img.content, ctype)},
                        timeout=300)
    body = r.json()
    if r.status_code != 200:
        raise ValueError(body.get("message") or body.get("error") or f"HTTP {r.status_code}")
    job = body["job_id"]
    slug = _slug(url, i)
    metrics = body.get("metrics") or {}
    row.update(
        status="ok", jobId=job,
        widthMm=body.get("width_mm"), heightMm=body.get("height_mm"), fabric=body.get("fabric"),
        stitchCount=metrics.get("stitches") or metrics.get("stitch_count"),
        colorCount=len(body.get("threads") or body.get("palette") or []),
        estimatedSewMinutes=round((body.get("estimated_sew_seconds") or 0) / 60, 1),
        threads=body.get("threads"), quality=body.get("quality"),
    )
    for fmt in inp.get("formats") or ["dst", "pes"]:
        f = await http.get(f"{API}/v1/digitize/{job}/{fmt}", timeout=120)
        f.raise_for_status()
        key = f"{slug}.{fmt}"
        await store.set_value(key, f.content, content_type="application/octet-stream")
        row[f"{fmt}Url"] = await store.get_public_url(key)
    if inp.get("includePreview", True):
        p = await http.get(f"{API}/v1/digitize/{job}/preview", timeout=120)
        if p.status_code == 200:
            key = f"{slug}-preview.png"
            await store.set_value(key, p.content, content_type="image/png")
            row["previewUrl"] = await store.get_public_url(key)
    return row


async def main() -> None:
    async with Actor:
        inp = await Actor.get_input() or {}
        urls = [u.strip() for u in inp.get("imageUrls") or [] if isinstance(u, str) and u.strip()]
        if not urls:
            await Actor.fail(status_message="Give at least one image URL in imageUrls.")
            return
        key = os.environ.get("STITCH_API_KEY")
        if not key:
            await Actor.fail(status_message="Service key missing; contact the developer.")
            return
        store = await Actor.open_key_value_store()
        ok = 0
        async with httpx.AsyncClient(headers={"X-API-Key": key, "User-Agent": "temsor-apify-actor/0.1"}) as http:
            for i, url in enumerate(urls, 1):
                try:
                    row = await _one(http, store, i, url, inp)
                except Exception as e:  # one bad image must not stop the batch
                    Actor.log.warning(f"{url}: {e}")
                    row = {"sourceUrl": url, "status": "failed", "error": str(e)[:300]}
                await Actor.push_data(row)
                if row["status"] == "ok":
                    ok += 1
                    charge = await Actor.charge(event_name=EVENT)
                    if getattr(charge, "event_charge_limit_reached", False):
                        Actor.log.info("Spending limit reached; stopping.")
                        break
                await Actor.set_status_message(f"{ok}/{len(urls)} designs digitized")
