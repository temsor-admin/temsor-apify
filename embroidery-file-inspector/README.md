# Embroidery File Inspector & Converter: DST, PES, JEF, EXP, VP3

Open **any machine-embroidery file** without embroidery software. Paste file URLs and get back, for each file, its real sewn size, stitch count, thread colours, trims, an estimated sewing time and a PNG preview of the stitches. Optionally convert every file to the formats your machines use.

Useful for embroidery shops checking customer files before quoting, marketplace sellers building listings, and anyone with a folder of DST files and no way to see what is inside.

## What you get for each file

| Field | Details |
|---|---|
| Size | Width and height in mm, measured from the stitches |
| Stitches | Stitch, jump and trim counts |
| Colours | Number of colour changes and colours; thread name, brand and code when the file stores them (PES, JEF, VP3 do; DST does not) |
| Sew time | Estimate at 700 stitches/min plus colour changes and trims |
| Preview | PNG render of the actual stitches |
| Conversions | Download links for DST, PES, JEF, EXP, VP3, XXX, U01 or PEC versions |

## Supported input formats

DST, DSB, DSZ, PES, PEC, JEF, SEW, EXP, VP3, HUS, XXX, U01, PCS, PCM, PCD, PCQ, KSM, TBF, STX, STC, PHB, PHC, MIT, TAP, NEW, MAX, ZHS, ZXY, GT, INB, EMD, EXY, FXY, SHV, SPX, JPX, 10O, 100, BRO, DAT and G-code.

The format is taken from the file extension in the URL. If your URLs have no extension, set **Format when the URL has no extension**.

## How to use

1. Add one or more **embroidery file URLs** (public links, for example from Google Drive "anyone with the link", Dropbox `?dl=1`, S3 or your own site).
2. Optionally choose **Convert to formats**.
3. Run. Every file becomes one row in the dataset. Converted files and previews are in the key-value store.

## Pricing

Pay per file: you are charged only for files that were read successfully. Failed or unreadable files are free.

## Output example

```json
{
  "sourceUrl": "https://example.com/logo.pes",
  "status": "ok",
  "format": "PES",
  "widthMm": 89.7,
  "heightMm": 89.7,
  "stitchCount": 11521,
  "jumpCount": 9,
  "trimCount": 8,
  "colorChangeCount": 4,
  "colorCount": 5,
  "threads": [{ "hex": "#c81e1e", "name": "Red", "brand": "Brother", "catalogNumber": "5" }],
  "estimatedSewMinutes": 17.9,
  "previewUrl": "https://api.apify.com/v2/key-value-stores/.../records/001-logo-preview.png",
  "dstUrl": "https://api.apify.com/v2/key-value-stores/.../records/001-logo.dst"
}
```

## Need a file made from an image?

Use [Embroidery Digitizer](https://apify.com/temsor/embroidery-digitizer) to turn logos and images into DST, PES, JEF, EXP and VP3 files.

## Notes

- Conversion keeps stitches, colour changes, trims and jumps. Formats without colour data (DST, EXP) get colours from the machine at sewing time.
- Files up to 20 MB each.
- Built on the open-source pyembroidery library.
