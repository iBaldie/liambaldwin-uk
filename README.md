# liambaldwin.uk

Personal site of Liam Baldwin: a home page and a page for **Loupe**, a macOS PDF viewer for print production.

Plain static HTML and CSS, no framework and no external requests.

- `public/` is the published site (Netlify `publish = "public"`).
- `build.py` generates the HTML pages into `public/` (`python3 build.py`). The generated pages are committed.
- `tools/og-template.html` is the template used for the social preview images.
- The Loupe download is a GitHub Release asset (`loupe-v1.0.0`), not stored in git.

Screenshots on the Loupe page use synthetic test PDFs.

© 2026 Liam Baldwin.

## Home page (branch `home-fantasy`)

Dark, cinematic home (`public/assets/home.css`), standalone from the Loupe pages. Fonts: Space Grotesk + DM Mono, self-hosted woff2 in `public/assets/fonts/` with their SIL OFL 1.1 licences.

Social links and the company URL live in the config block at the top of `build.py` (`SOCIAL`, `COMPANY_URL`). `SHOW_PLACEHOLDERS` must stay `False`. The now-playing widget is still a labelled sample; set `NOW_PLAYING["live"]` to `True` once a Netlify function at `/.netlify/functions/now-playing` exists (see `public/assets/now-playing.js`).
