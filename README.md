# liambaldwin.uk

Personal site of Liam Baldwin: a home page and a page for **Loupe**, a macOS PDF viewer for print production.

Plain static HTML and CSS, no framework and no external requests.

The home page uses `public/assets/home.css` and is visually separate from the Loupe page (`public/assets/style.css`).

- `public/` is the published site (Netlify `publish = "public"`).
- `build.py` generates the HTML pages into `public/` (`python3 build.py`). The generated pages are committed.
- `tools/og-template.html` is the template used for the social preview images.
- The Loupe download is a GitHub Release asset (`loupe-v1.0.0`), not stored in git.

Screenshots on the Loupe page use synthetic test PDFs.

© 2026 Liam Baldwin.
