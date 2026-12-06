#!/bin/bash
# Renders poster.html to high-agency-poster.pdf (18x24 in) and a preview PNG.
set -e
cd "$(dirname "$0")"
CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
"$CHROME" --headless=new --disable-gpu --no-pdf-header-footer \
  --print-to-pdf=high-agency-poster.pdf "file://$PWD/poster.html" 2>/dev/null
"$CHROME" --headless=new --disable-gpu --hide-scrollbars --window-size=1728,2304 \
  --screenshot=preview.png "file://$PWD/poster.html" 2>/dev/null
# Bleed version for print shops: 18.25x24.25 in (0.125 in bleed on every side).
python3 - <<'PY'
s = open('poster.html').read()
s = s.replace('@page { size: 18in 24in; margin: 0; }', '@page { size: 18.25in 24.25in; margin: 0; }')
s = s.replace('html, body { width: 1728px; height: 2304px; }', 'html { width: 1752px; height: 2328px; overflow: hidden; } body { width: 1728px; height: 2296px; zoom: 1.01389; }')
open('.bleed.html', 'w').write(s)
PY
"$CHROME" --headless=new --disable-gpu --no-pdf-header-footer \
  --print-to-pdf=high-agency-poster-bleed.pdf "file://$PWD/.bleed.html" 2>/dev/null
rm -f .bleed.html
# 24x36 in version (taller layout), kept beside the 18x24.
python3 make_24x36.py
"$CHROME" --headless=new --disable-gpu --no-pdf-header-footer \
  --print-to-pdf=high-agency-poster-24x36.pdf "file://$PWD/poster-24x36.html" 2>/dev/null
"$CHROME" --headless=new --disable-gpu --hide-scrollbars --window-size=2304,3456 \
  --screenshot=preview-24x36.png "file://$PWD/poster-24x36.html" 2>/dev/null
# Sticker sheet: letter size, PDF and 300 dpi PNG.
"$CHROME" --headless=new --disable-gpu --no-pdf-header-footer \
  --print-to-pdf=stickers/sticker-sheet.pdf "file://$PWD/stickers/sheet.html" 2>/dev/null
"$CHROME" --headless=new --disable-gpu --hide-scrollbars --window-size=816,1056 --force-device-scale-factor=3.125 \
  --screenshot=stickers/sticker-sheet.png "file://$PWD/stickers/sheet.html" 2>/dev/null
echo built
