"""Tell search engines the site has changed. Run on the Mac mini after a production deploy.

    python3 submit.py

Two things happen, and each reports its own result:

- Google: the sitemap is submitted to the Search Console property for natemcguire.com, with the
  Search Console sign-in that already lives in ~/.config/natebot (made by the boats project's
  scripts/seo/search-console.py). Nothing is opened in a browser: if that sign-in has lapsed, this
  says so and stops.
- Bing, Yandex, Seznam, Naver and the others behind IndexNow: every address in the sitemap is sent
  to api.indexnow.org. The key is the name of the .txt file in site/ whose content is its own name.

Never prints credentials.
"""
import json
import re
import sys
import time
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlencode, urlsplit
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent
HOST = "natemcguire.com"
SITEMAP = f"https://{HOST}/sitemap.xml"
PROPERTIES = (f"sc-domain:{HOST}", f"https://{HOST}/")
SCOPE = "https://www.googleapis.com/auth/webmasters"
CLIENT = Path.home() / ".config/natebot/gmail-oauth-client.json"
TOKEN = Path.home() / ".config/natebot/search-console-token.json"
API = "https://www.googleapis.com/webmasters/v3"


class Failure(Exception):
    """A problem that is safe to show: it never carries a response body or a credential."""


def call(url, *, method="GET", token=None, form=None, body=None):
    headers = {"Accept": "application/json"}
    data = None
    if token:
        headers["Authorization"] = "Bearer " + token
    if form is not None:
        data = urlencode(form).encode()
        headers["Content-Type"] = "application/x-www-form-urlencoded"
    if body is not None:
        data = json.dumps(body).encode()
        headers["Content-Type"] = "application/json; charset=utf-8"
    try:
        with urlopen(Request(url, data=data, headers=headers, method=method), timeout=30) as response:
            text = response.read()
            return response.status, (json.loads(text) if text.strip().startswith(b"{") else {})
    except HTTPError as error:
        raise Failure(f"{method} {urlsplit(url).netloc}{urlsplit(url).path}: HTTP {error.code}") from None
    except (URLError, TimeoutError):
        raise Failure(f"{method} {urlsplit(url).netloc}: no answer") from None


def sitemap_addresses():
    return re.findall(r"<loc>([^<]+)</loc>", (ROOT / "site/sitemap.xml").read_text())


def google():
    try:
        client = json.loads(CLIENT.read_text()).get("installed", {})
        saved = json.loads(TOKEN.read_text())
    except (OSError, ValueError):
        raise Failure("no saved Search Console sign-in in ~/.config/natebot") from None
    scopes = saved.get("scope", [])
    if SCOPE not in (scopes.split() if isinstance(scopes, str) else scopes):
        raise Failure("the saved sign-in does not cover Search Console")
    token = saved.get("access_token")
    if not token or saved.get("expires_at", 0) < time.time() + 60:
        if not saved.get("refresh_token"):
            raise Failure("the saved Search Console sign-in has lapsed and cannot renew itself")
        _, fresh = call(
            client["token_uri"],
            method="POST",
            form=dict(
                client_id=client["client_id"],
                client_secret=client["client_secret"],
                refresh_token=saved["refresh_token"],
                grant_type="refresh_token",
            ),
        )
        token = fresh.get("access_token")
        if not token:
            raise Failure("the saved Search Console sign-in could not be renewed")

    _, sites = call(API + "/sites", token=token)
    mine = {
        site["siteUrl"]
        for site in sites.get("siteEntry", [])
        if site.get("permissionLevel") in ("siteOwner", "siteFullUser")
    }
    chosen = next((name for name in PROPERTIES if name in mine), None)
    if not chosen:
        raise Failure(f"that Google account has no Search Console property for {HOST}")
    sitemaps = API + "/sites/" + quote(chosen, safe="") + "/sitemaps"
    call(sitemaps + "/" + quote(SITEMAP, safe=""), method="PUT", token=token)
    _, listing = call(sitemaps, token=token)
    for entry in listing.get("sitemap", []):
        if entry.get("path") == SITEMAP:
            return f"sitemap submitted to {chosen} (last submitted {entry.get('lastSubmitted', 'just now')})"
    return f"sitemap submitted to {chosen}"


def indexnow(addresses):
    keys = [p.stem for p in (ROOT / "site").glob("*.txt") if p.read_text().strip() == p.stem]
    if len(keys) != 1:
        raise Failure("expected exactly one IndexNow key file in site/")
    status, _ = call(
        "https://api.indexnow.org/indexnow",
        method="POST",
        body={"host": HOST, "key": keys[0], "keyLocation": f"https://{HOST}/{keys[0]}.txt", "urlList": addresses},
    )
    return f"{len(addresses)} addresses accepted (HTTP {status})"


def main():
    addresses = sitemap_addresses()
    failed = False
    for name, job in (("Google Search Console", google), ("IndexNow", lambda: indexnow(addresses))):
        try:
            print(f"{name}: {job()}")
        except Failure as problem:
            failed = True
            print(f"{name}: FAILED: {problem}", file=sys.stderr)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
