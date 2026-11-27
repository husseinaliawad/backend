# Image assets

- `brand/axiora-software-studio-logo.png`: the original stacked AXIORA Software Studio logo, retained unchanged for other branding uses.
- `brand/axiora-horizontal-light.svg` and `brand/axiora-horizontal-dark.svg`: compact vector compositions for navigation, footer, authentication, and administration. Geometric lettering and the subtitle are paths, so they do not require fonts. Both variants retain the cyan accent; the theme selects the appropriate wordmark color.
- `projects/hawlak.png` and `projects/tawkid.png`: the supplied project screenshots referenced by the portfolio database and initial project catalog.
- `architecture.webp`, `collaboration.webp`, `engineering.webp`, and `workspace.webp`: locally stored editorial photography. Source information is in `CREDITS.md`.

Keep bundled images here rather than in the backend root. Templates and database records use root-relative `/static/images/...` URLs, which also work in Docker deployments.

Dashboard uploads remain in the existing persistent `data/uploads` storage and continue to use `/api/media/...` URLs. Moving bundled images does not move or delete dashboard uploads.

Logo sizing and navigation alignment live in `/static/branding.css`. The original PNG setting selects the bundled horizontal presentation without rewriting database settings. Custom dashboard logos use the same reserved space, render without cropping or an additional visible company name, and fall back to the bundled SVG variants if loading fails.
