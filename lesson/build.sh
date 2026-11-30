#!/bin/sh
# Builds the four print PDFs from src/*.html. Run: sh build.sh
cd "$(dirname "$0")"
CH="$HOME/.cache/hyperframes/chrome/chrome-headless-shell/mac_arm-152.0.7977.30/chrome-headless-shell-mac-arm64/chrome-headless-shell"
sed 's/KEY_DISPLAY/none/' src/exit-ticket.html > src/_ticket.html
sed -e 's/KEY_DISPLAY/block/' -e 's/<title>Exit Ticket/<title>Answer Key/' -e 's/<h1>Exit Ticket · Least Squares/<h1>Exit Ticket Answer Key · Least Squares/' src/exit-ticket.html \
  | sed '/<\/body>/{
r src/key-extra.html
d
}' > src/_key.html && echo '</body></html>' >> src/_key.html
pdf() { "$CH" --headless --no-pdf-header-footer --allow-file-access-from-files --print-to-pdf="$2" "file://$PWD/src/$1" 2>/dev/null; }
pdf lesson-plan.html Lesson-Plan.pdf
pdf handout.html Handout.pdf
pdf _ticket.html Exit-Ticket.pdf
pdf _key.html Exit-Ticket-Answer-Key.pdf
rm -f src/_ticket.html src/_key.html
