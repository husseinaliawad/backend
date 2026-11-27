# AXIORA performance update

- Public HTML uses one database query for the required published collections and company settings; no database cache or migration, so dashboard changes remain visible immediately. The public API still returns all public collections.
- Gzip for text responses; already compressed image formats bypass gzip. Private/auth responses remain no-store; public HTML is private and revalidated. Static assets have cache headers; CSS/JS links use content fingerprints.
- Fonts are self-hosted WOFF2 subsets with original family names, weights, and licenses. Language-specific preloads and a bounded text-only Font Loading API gate prevent normal fallback-font switching. Content-hashed font files use a one-year immutable cache; font declarations load before the design styles. The pre-paint theme script remains inline and unchanged. Details: `static/fonts/README.md`.
- Optimized WebP project screenshots are served in public templates while original PNG files and database URLs remain intact. Responsive photo variants are used in homepage and shared editorial photographs.
- Initial viewport content no longer waits for reveal animations; below-fold reveals are shorter.
- Existing upload storage, accounts, routes, seed behavior and dashboard logic are preserved. No dependencies added. No server, tests, browser previews or deployment were run.
- Render instance cold starts, external network and third-party images can still affect loading times.
