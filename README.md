# staybrunch.com — The Brunch House (static preview)

Static rebuild of www.staybrunch.com for GitHub Pages. Bookings stay on eviivo (`book.staybrunch.com`).

- Edit content in `build.py` (rooms, FAQ, links) and `src/` (CSS/JS/photos/fonts), then run `python3 build.py` → `prod/`.
- Push to `main`; the Pages workflow deploys `prod/`.
- **Preview mode** (default): `noindex, nofollow`, no `CNAME`, served at https://thesgtpepper.github.io/staybrunch/.
- **Launch**: set `LIVE_MODE = True` in `build.py`, rebuild, push. That writes `CNAME` (www.staybrunch.com), drops noindex, and adds `robots.txt` + `sitemap.xml`. DNS changes are a separate, manual step.
