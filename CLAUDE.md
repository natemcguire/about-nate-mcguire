# CLAUDE.md

**natemcguire.com**: Nate McGuire's personal site. The home page is his name and three roles set around a rounded
triangle with physics and sound, plus two "for fun" links. A hidden menu leads to About, Author and Resume pages; the
Author page lists 21 articles. Read [README.md](README.md) first; it is current.

## How it's built

- `site/` is deployed as is. No build step, no npm dependencies, no framework. Keep it that way.
- `site/physics.mjs` is pure (no DOM) and covered by `node --test test/*.test.mjs`. `site/main.mjs` is the
  canvas, input, sound and state; check changes to it in a browser.
- The copy is `TEXT` in `site/main.mjs`; `site/index.html` repeats it as the no-JavaScript and screen-reader text.
  Change both together.
- The `<head>` of every page carries what search engines show: the title, the description, and structured data (the
  same Person on each page, with his LinkedIn, X, GitHub and Medium profiles as `sameAs`; those links are not shown on
  the pages). Nate's rule (2026-11-14): no employer and no specific company names anywhere in that metadata.
- His employer is not named anywhere on the site, in metadata or in text. The About, Resume and article text does name
  Mayven Studios, Saltwater and past clients: that text is Nate's own, kept from the old site (2026-11-16).
- The other pages must not disturb the home page's look (Nate, 2026-11-16): same typeface, one weight, the two current
  colours, nothing added to the home page that shows without the hidden gesture.
- The articles were converted once from the old site, without their charts and diagrams. There is no generator: edit
  the HTML files.
- Tuning lives in the constants at the top of `site/main.mjs`.
- Browser checks run headless on the MacBook Pro, not in Chrome on the Mac mini: serve `site/` on the mini, forward
  the port with `ssh -R` to `macbook-pro`, and drive headless Chrome there. The project is not copied to the Pro.
- On a phone, tilt and shake move the triangle (`devicemotion` and `deviceorientation`). The sensors need HTTPS and an
  iPhone asks permission on the first tap, so that part can only be tried on a deployed preview. iPhones report the
  sensor with the opposite sign to Android; `phone.sign` in `site/main.mjs` handles it.

## Deploy

Cloudflare Pages project `natemcguire-v2`, direct upload from the Mac mini (not Git-triggered):

```sh
python3 deploy.py --preview    # preview URL
python3 deploy.py              # production
```

- After a production deploy that adds or changes pages, run `python3 submit.py` (Search Console sitemap and IndexNow).
- Branch is `master`. Google Analytics: G-MP2PD28L5S, on every page.
- The GitHub remote `origin` is a public repo.
- The repository's history starts on 2026-11-14 with this one-page site; Nate had the earlier history erased from
  GitHub. A full backup of the old history is the file `.git/history-before-2026-11-14.bundle` on the Mac mini.
- Untracked leftovers from the old site (`v2/articles/`, `v3/`, `design-briefs/candidates-round4/`, `_air-wip-*`,
  `_mini-untracked-*`, `.releases/`) stay on disk until Nate clears them.
