# Embroidery Digitizer: image or logo to DST, PES, JEF, EXP, VP3

Turn logos and flat artwork into **ready-to-sew machine embroidery files** automatically. Paste image URLs, pick the final size and fabric, and get back embroidery files for every major machine brand plus a stitch preview and a thread list.

No digitizing software, no waiting a day for a freelancer, no manual tracing.

## What you get for each image

| Output | Details |
|---|---|
| Embroidery files | **DST** (Tajima and most commercial machines), **PES** (Brother, Babylock), **JEF** (Janome), **EXP** (Melco, Bernina), **VP3** (Husqvarna, Pfaff) |
| Stitch preview | PNG render of the actual stitches, not of the source image |
| Thread list | Each colour with matching Brother and Janome thread codes |
| Metrics | Final width and height in mm, stitch count, colour count, estimated sewing time |
| Quality report | Density, small details that may not sew cleanly, and fixes that were applied |

## How to use

1. Add one or more **image URLs** (PNG, JPG, WEBP or SVG).
2. Set the **design width in mm**. Typical sizes: left chest 80-100 mm, cap front 50-60 mm, jacket back 250 mm.
3. Choose the **fabric**. Density, underlay and pull compensation are tuned for it.
4. Pick the **file formats** you need and run.

Every image becomes one row in the dataset with download links for its files.

## Best results

- Flat logos with a few solid colours: badges, wordmarks, icons, mascots, patches.
- An image at least 500 px wide.
- Photographs and soft gradients are reduced to flat colour areas. They will sew, but they will not look like a photo.

## Pricing

You pay **per design that is digitized successfully**. Failed images (a broken URL or an unreadable file) are not charged. The price per design is shown on this page.

## Use it from code, Make, Zapier or an AI agent

Like every Apify Actor, it runs over the API, on a schedule, from Make, Zapier or n8n, and from AI agents through the Apify MCP server. A typical setup: a print-on-demand or custom apparel shop receives a customer's logo, and this Actor turns it into a DST file for the production floor.

## Input example

```json
{
  "imageUrls": ["https://example.com/logo.png"],
  "widthMm": 90,
  "fabric": "pique",
  "formats": ["dst", "pes"]
}
```

## Output example

```json
{
  "sourceUrl": "https://example.com/logo.png",
  "status": "ok",
  "widthMm": 90,
  "heightMm": 41.4,
  "stitchCount": 6768,
  "colorCount": 4,
  "estimatedSewMinutes": 15.7,
  "dstUrl": "https://api.apify.com/v2/key-value-stores/.../records/001-logo.dst",
  "pesUrl": "https://api.apify.com/v2/key-value-stores/.../records/001-logo.pes",
  "previewUrl": "https://api.apify.com/v2/key-value-stores/.../records/001-logo-preview.png"
}
```

## Notes

- Only digitize artwork you own or have the right to use.
- Always do a test sew-out on scrap fabric before a production run.
- Built on the [Stitch My Logo](https://stitchmylogo.com) engine. For interactive editing (split colours, add text, reshape), use the web editor there.
