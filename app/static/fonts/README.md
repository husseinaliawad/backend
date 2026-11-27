# Local AXIORA fonts

These are the original families already used by the site. Font families, sizes,
weights, line heights, spacing, and language rules in the design stylesheets are
unchanged. No third-party font requests are made at runtime.

## Official sources and licenses

Downloaded without modifying the font binaries from Google's official font
delivery service, using the Google Fonts CSS2 API. The exact source URL, supplied
Unicode range, weight, local filename, and byte count of every subset are retained
in `manifest.json`. Original license texts are included beside each family:

- Alexandria: `alexandria/OFL.txt`; https://github.com/google/fonts/tree/main/ofl/alexandria
- IBM Plex Sans Arabic: `ibmplexsansarabic/OFL.txt`; https://github.com/google/fonts/tree/main/ofl/ibmplexsansarabic
- Manrope: `manrope/OFL.txt`; https://github.com/google/fonts/tree/main/ofl/manrope

All three families use the SIL Open Font License 1.1. The upstream family names
and copyright notices are preserved. There is no installed-font `local()` source
that could select an unrelated font release on a visitor's computer.

## Included styles and subsets

- Alexandria: variable normal weight 400–600; Arabic, Latin, Latin Extended.
- IBM Plex Sans Arabic: normal weights 400, 500, 600; Arabic, Latin, Latin Extended.
- Manrope: variable normal weight 400–700; Latin, Latin Extended.

The declared weights match the old hosted stylesheet request. Existing browser
synthesis for bold or italic elements is unchanged. Unused Cyrillic, Greek, and
Vietnamese subsets and unused font weights were not downloaded. Subsets are the
official supplier's script subsets, including Arabic marks and presentation
forms; they are not limited to the site's current text. Latin Extended files
are available for names/content that need them and load only when used.

Fourteen WOFF2 files total 317,476 bytes (approximately 310 KiB) on disk. This is
the complete available collection, not the payload fetched on every page.

## Loading behavior

`/static/fonts.css` supplies the original `@font-face` declarations and Unicode
ranges with `font-display: block`, before the main design styles. The template
preloads only the chosen language's critical subsets, using exactly the same
URLs as the declarations and anonymous font CORS mode:

- English: the Latin Manrope variable file, covering every English UI weight.
- Arabic: Arabic/Latin Alexandria and Arabic/Latin IBM Plex Sans Arabic at the
  three existing body/UI weights. These also cover mixed Latin names and numbers.

`/static/font-loading.js` runs inline in the head after the font declarations,
following the existing inline theme bootstrap pattern. It explicitly requests
the critical faces and waits for the parsed page's actually used fonts. Only
glyph painting is suppressed briefly: images, vector logos, SVG icons, layout,
buttons, and backgrounds remain present. There is no loading screen and no
storage flag that incorrectly assumes a font is ready in a new document.

The readiness wait has a 1.8-second deadline. On failure or timeout the page uses
the existing system fallback stack for that document; a late download does not
cause a second font replacement. Future navigation can retry using the HTTP
cache. Without JavaScript or the Font Loading API, the browser's finite native
`font-display: block` period provides the fallback and readable text. Exceptional
slow/failing requests can therefore show system fonts; permanent invisible text
is avoided. No font properties are changed in the normal successful path.

Dark/light changes do not rerun the loader or change font selection. The same
head is shared by public pages, administration, sign-in, and the client portal.

## Caching and deployment

Each WOFF2 filename contains the first twelve characters of its SHA-256 digest.
FastAPI serves those files as `font/woff2` with a one-year immutable cache header.
Preloads and CSS declarations share the same URL, so requests are reused. The
existing content fingerprint mechanism also versions `fonts.css`. Existing text
compression and other asset cache behavior are retained; WOFF2 is not gzipped
again. Docker already copies the entire `app/` directory, including these files.

To update a family, download the official requested subsets and license again,
give changed binaries their new digest filenames, and update both `fonts.css`
and `manifest.json` together. Runtime downloads from external font services are
not needed.

Implementation only: no server, browser, screenshots, previews, tests, validation
commands, deployment, or GitHub push were performed for this change.
