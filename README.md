# River Levels USA

Live: https://river-levels-usa.pages.dev

Owned by Daniel Vahab. Free, no registration, no paid APIs.

How it updates: `.github/workflows/refresh.yml` rebuilds the site from free public data on a schedule and publishes it as the release asset `current/site.zip`. `markbabyname123/civic-sites` > `.github/workflows/daily-data-sites-deploy.yml` (which holds the Cloudflare token) deploys that snapshot to the Cloudflare Pages project `river-levels-usa` every day. No secrets live in this repo.

## Generator notes

# River levels (USGS Water Services)
Run: `python build.py` (~51 API calls). Pages ship the last reading and refresh live in the visitor's browser from USGS.
Untested vs live API. Not included: "floatable" ratings (needs your own flow thresholds per river), flood stage (NWS API is a good add).
Rebuild daily so the site list stays current.

