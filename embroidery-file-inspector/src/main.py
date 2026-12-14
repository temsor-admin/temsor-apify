"""Embroidery File Inspector & Converter: stats, thread list, preview and format conversion for DST/PES/JEF/... files."""
import os
import re

import httpx
from apify import Actor

from .inspect_file import READ_EXT, WRITE_EXT, ext_from, read, stats, write

EVENT = "file-inspected"
MAX_BYTES = 20 * 1024 * 1024


def _slug(url: str, i: int) -> str:
    name = os.path.basename(url.split("?")[0].rstrip("/")) or f"file-{i}"
    name = re.sub(r"\.[A-Za-z0-9]+$", "", name)
    return f"{i:03d}-" + (re.sub(r"[^A-Za-z0-9_-]+", "-", name)[:40].strip("-") or "file")


async def _one(http: httpx.AsyncClient, store, i: int, url: str, inp: dict) -> dict:
    r = await http.get(url, follow_redirects=True, timeout=60)
    r.raise_for_status()
    if len(r.content) > MAX_BYTES:
        raise ValueError("file larger than 20 MB")
    ext = ext_from(str(r.url)) or ext_from(url)
    if ext not in READ_EXT and inp.get("assumeFormat"):
        ext = inp["assumeFormat"].lower().lstrip(".")
    if not ext:
        raise ValueError("cannot tell the file format from the URL; set 'assumeFormat'")
    pat = read(r.content, ext)
    row = {"sourceUrl": url, "status": "ok", "format": ext.upper(), "fileSizeBytes": len(r.content)}
    row.update(stats(pat))
    slug = _slug(url, i)
    for fmt in inp.get("convertTo") or []:
        fmt = fmt.lower()
        if fmt not in WRITE_EXT or fmt == ext:
            continue
        key = f"{slug}.{fmt}"
        await store.set_value(key, write(pat, fmt), content_type="application/octet-stream")
        row[f"{fmt}Url"] = await store.get_public_url(key)
    if inp.get("includePreview", True):
        key = f"{slug}-preview.png"
        await store.set_value(key, write(pat, "png"), content_type="image/png")
        row["previewUrl"] = await store.get_public_url(key)
    return row


async def main() -> None:
    async with Actor:
        inp = await Actor.get_input() or {}
        urls = [u.strip() for u in inp.get("fileUrls") or [] if isinstance(u, str) and u.strip()]
        if not urls:
            await Actor.fail(status_message="Give at least one embroidery file URL in fileUrls.")
            return
        store = await Actor.open_key_value_store()
        ok = 0
        async with httpx.AsyncClient(headers={"User-Agent": "temsor-apify-actor/0.1"}) as http:
            for i, url in enumerate(urls, 1):
                try:
                    row = await _one(http, store, i, url, inp)
                except Exception as e:  # one bad file must not stop the batch
                    Actor.log.warning(f"{url}: {e}")
                    row = {"sourceUrl": url, "status": "failed", "error": str(e)[:300]}
                await Actor.push_data(row)
                if row["status"] == "ok":
                    ok += 1
                    charge = await Actor.charge(event_name=EVENT)
                    if getattr(charge, "event_charge_limit_reached", False):
                        Actor.log.info("Spending limit reached; stopping.")
                        break
                await Actor.set_status_message(f"{ok}/{len(urls)} files inspected")
