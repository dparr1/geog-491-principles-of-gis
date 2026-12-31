#!/usr/bin/env bash
# Build step for the geog491.org Worker (Cloudflare Workers Builds).
# Run by `npx wrangler deploy` through build.command in wrangler.jsonc.
#
# Cloudflare's build image has no Quarto, so install a pinned version, then
# render the gated book (geog491 profile adds the Supabase sign-in gate) into
# _book/, which wrangler uploads. The book has no R or other executable code.
set -euo pipefail

QUARTO_VERSION="1.11.9"   # keep in step with the GitHub Action's Quarto

if ! command -v quarto >/dev/null 2>&1; then
  dir="${TMPDIR:-/tmp}/quarto-${QUARTO_VERSION}"
  if [ ! -x "${dir}/bin/quarto" ]; then
    echo "Installing Quarto ${QUARTO_VERSION}..."
    mkdir -p "${dir}"
    curl -fsSL "https://github.com/quarto-dev/quarto-cli/releases/download/v${QUARTO_VERSION}/quarto-${QUARTO_VERSION}-linux-amd64.tar.gz" \
      | tar -xz -C "${dir}" --strip-components=1
  fi
  export PATH="${dir}/bin:${PATH}"
fi

quarto --version
quarto render --to html --profile geog491

# Instructor admin page (geog491.org/admin/). Copied in only here, so it is
# never part of the public daveparr.com copy rendered by the GitHub Action.
rm -rf _book/admin
cp -R admin _book/admin

# Live polls, the phone side (geog491.org/live/): students answer the
# questions you present from /admin/live.html. geog491.org only.
rm -rf _book/live
cp -R live _book/live

# Home-screen app files (manifest, icons, splash screens, offline page,
# service worker) go in the site root, where assets/pwa-head.html links to
# them. geog491.org only.
cp pwa/site.webmanifest pwa/sw.js pwa/offline.html pwa/*.png _book/
rm -rf _book/splash
cp -R pwa/splash _book/splash

# The PDF textbook is built by the GitHub Action and published as a GitHub
# release asset (it's over Cloudflare's 25 MiB per-file limit). Point the
# "Download PDF" links straight at it, and redirect the old
# /Principles-of-GIS.pdf path there too, so students always get
# the latest PDF. (_redirects is read by Cloudflare, not served.)
PDF_URL="https://github.com/dparr1/geog-491-principles-of-gis/releases/download/textbook-pdf/Principles-of-GIS.pdf"
find _book -name '*.html' -print0 | xargs -0 sed -E -i \
  "s#href=\"(\.\.?/)*Principles-of-GIS\.pdf\"#href=\"${PDF_URL}\"#g"
cat > _book/_redirects <<REDIRECTS
/Principles-of-GIS.pdf ${PDF_URL} 302
REDIRECTS
