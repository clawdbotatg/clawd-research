#!/bin/bash
# Renders poster.html to high-agency-poster.pdf (18x24 in) and a preview PNG.
set -e
cd "$(dirname "$0")"
CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
"$CHROME" --headless=new --disable-gpu --no-pdf-header-footer \
  --print-to-pdf=high-agency-poster.pdf "file://$PWD/poster.html" 2>/dev/null
"$CHROME" --headless=new --disable-gpu --hide-scrollbars --window-size=1728,2304 \
  --screenshot=preview.png "file://$PWD/poster.html" 2>/dev/null
echo built
