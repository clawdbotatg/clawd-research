# High agency poster for kids

`high-agency-poster.pdf` is an 18×24 in poster. It puts George Mack's essay
[High Agency in 30 Minutes](https://www.highagency.com/) into kid words.
`poster-2x.png` is the same thing as an image.

- To print the poster: send `high-agency-poster.pdf` (18×24 in). If the shop asks for bleed, send `high-agency-poster-bleed.pdf` (18.25×24.25 in, trims to 18×24).
- `high-agency-poster-24x36.pdf` is a taller 24×36 in version, made by `make_24x36.py` from `poster.html`. The art is softer at that size.
- To print stickers: `stickers/sticker-sheet.pdf` is one letter-size sheet with all ten. `stickers/*.png` are the single stickers with clear backgrounds, sharp up to about 2 in.
- Edit `poster.html`, then run `./build.sh` to rebuild the PDF and `preview.png`.
- `gen.py` makes the paintings and stickers in `art/` (gpt-image through the LLM gateway; needs `BANKR_API_KEY` and `BANKR_BASE_URL`).
- Fonts are from Google Fonts, OFL licensed.

![preview](preview.png)

## Art resolution

Art is upscaled 4x with Real-ESRGAN (`realesrgan-x4plus`) so it prints sharp: hero 7200 px wide, poster stickers 1440 px, single stickers 1600 px.
