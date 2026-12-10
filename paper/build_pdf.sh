#!/usr/bin/env bash
# Build the JOSS draft PDF (paper/paper.pdf).
#   Option 1 (recommended, needs Docker):   bash paper/build_pdf.sh
#   Option 2 (no Docker): clone https://github.com/openjournals/inara, install pandoc >= 3.6,
#     TeX Live (lualatex + packages listed in inara's Dockerfile) and the Hack font, then
#     INARA=/path/to/inara bash paper/build_pdf.sh
set -euo pipefail
cd "$(dirname "$0")"
if [[ -n "${INARA:-}" ]]; then
  make -C "$INARA" pdf ARTICLE="$PWD/paper.md"
  cp "$INARA/publishing-artifacts/paper.pdf" paper.pdf
else
  docker run --rm --volume "$PWD":/data --user "$(id -u):$(id -g)" --env JOURNAL=joss openjournals/inara
fi
echo "-> $(pwd)/paper.pdf"
