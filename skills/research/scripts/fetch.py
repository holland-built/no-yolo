#!/usr/bin/env python3
"""Read-only lookups for the research skill. Standard library only; uses no login, cookie or key.

  fetch.py web "<words>" [--days N]       web search (site:x.com or site:reddit.com also works)
  fetch.py page <url> [--max N]           one page as text
  fetch.py hn "<words>" [--days N]        Hacker News stories
  fetch.py hn-thread <id>                 comments on one story
  fetch.py subs <prefix>                  subreddits whose name starts with this
  fetch.py reddit <subreddit> ["<words>"] [--days N]   posts, most discussed first
  fetch.py reddit-thread <id or url>      one post and its best comments
  fetch.py github "<words>"               repositories
  fetch.py releases <owner/repo>          latest releases
  fetch.py issues <owner/repo> "<words>"  issues, closest match first

Exit code 0: it ran ("No results" means it looked and found none). 1: the route failed.
"""
import argparse
import html
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from urllib.parse import urlencode

FIRECRAWL = os.environ.get("FIRECRAWL_URL", "http://localhost:3002/v2")  # your own Firecrawl server
REDDIT = "https://arctic-shift.photon-reddit.com/api"  # public archive; reddit.com refuses scripts
HN = "https://hn.algolia.com/api/v1"
GITHUB = "https://api.github.com"


def get(url, params=None):
    if params:
        url += "?" + urlencode(params)
    request = urllib.request.Request(url, headers={"User-Agent": "research-skill/1.0"})
    with urllib.request.urlopen(request, timeout=40) as reply:
        return reply.read().decode("utf-8", "replace")


def home(path, body):
    """Ask the home server through curl, as the owner's own notes do: Homebrew's Python gets "No route to host"."""
    done = subprocess.run(["curl", "-sS", "--fail", "-m", "90", "-H", "Content-Type: application/json",
                           "--data-binary", "@-", f"{FIRECRAWL}/{path}"],
                          input=json.dumps(body), capture_output=True, text=True)
    if done.returncode:
        raise OSError(done.stderr.strip() or f"curl stopped with code {done.returncode}")
    return json.loads(done.stdout)["data"]


def reddit_get(path, params):
    """The archive often answers 422 "slow down" to a good request, so wait and ask again."""
    for attempt in range(6):
        try:
            return json.loads(get(f"{REDDIT}/{path}", params))["data"] or []
        except urllib.error.HTTPError as error:
            if error.code not in (422, 429) or attempt == 5:
                raise
            time.sleep(4 + 3 * attempt)


def day(stamp):
    return datetime.fromtimestamp(int(stamp), timezone.utc).strftime("%Y-%m-%d")


def clean(text, limit):
    text = html.unescape(re.sub(r"<[^>]+>", " ", text or ""))
    text = re.sub(r"\s+", " ", text).strip()
    return text if len(text) <= limit else text[:limit] + "..."


def post_day(url):
    """An X post's number holds the moment it was posted."""
    found = re.search(r"(?:x|twitter)\.com/\w+/(?:status|article)/(\d{15,})", url)
    return day(((int(found.group(1)) >> 22) + 1288834974657) / 1000) + "  " if found else ""


def web(args):
    body = {"query": args.words, "limit": 10}
    if args.days:
        body["tbs"] = "qdr:" + next((code for most, code in ((1, "d"), (7, "w"), (31, "m")) if args.days <= most), "y")
    site = re.search(r"site:([\w.-]+)", args.words)
    rows, failed = [], None
    try:
        rows = [(r["url"], r.get("title"), r.get("description")) for r in home("search", body).get("web") or []]
    except (OSError, ValueError, KeyError) as error:
        failed = error
    if not rows:
        print(f"[home search server: {failed or 'no results'}; trying Bing's feed, no date filter]", file=sys.stderr)
        feed = ET.fromstring(get("https://www.bing.com/search", {"format": "rss", "q": args.words}))
        rows = [(i.findtext("link") or "", i.findtext("title"), i.findtext("description")) for i in feed.iter("item")]
        if site:  # Bing's feed ignores site:
            rows = [r for r in rows if re.match(rf"https?://([\w-]+\.)*{re.escape(site.group(1))}(/|$)", r[0])]
        if failed and site and not rows:
            raise OSError(f"the fallback cannot search inside {site.group(1)}")
    return [f"{post_day(url)}{clean(title, 120)}\n  {url}\n  {clean(text, 250)}" for url, title, text in rows]


# Shown in place of the page by sites that turn scripts away. Looked for only near the top, because a
# long article may mention one of these.
BOT_CHECK = re.compile(r"making sure you're not a bot|verify(?:ing)? (?:that )?you are (?:a )?human|"
                       r"checking your browser before|just a moment\.\.\.|enable javascript and cookies to continue", re.I)


def page(args):
    if not re.match(r"https?://", args.url):
        sys.exit("page needs a full http or https address")
    if re.match(r"https?://([\w-]+\.)*(reddit\.com|redd\.it)(/|$)", args.url):
        sys.exit("reddit.com refuses scripts; use reddit-thread with this address")
    text = ""
    if shutil.which("scrapling"):
        with tempfile.TemporaryDirectory() as folder:
            out = os.path.join(folder, "page.md")
            command = ["scrapling", "extract", "get", args.url, out, "--ai-targeted"]
            try:
                log = subprocess.run(command, capture_output=True, text=True, timeout=60).stderr
            except subprocess.TimeoutExpired:
                log = ""
            refused = re.search(r"Fetched \(([45]\d\d)\)", log)
            if refused and refused.group(1) in ("404", "410"):
                raise OSError(f"the page answered {refused.group(1)}")
            if os.path.exists(out) and not refused:
                with open(out, encoding="utf-8", errors="replace") as saved:
                    text = saved.read()
    if len(text.strip()) < 500:  # blocked, or drawn by JavaScript
        body = {"url": args.url, "formats": ["markdown"], "waitFor": 3000}
        data = home("scrape", body)
        status = (data.get("metadata") or {}).get("statusCode", 200)
        if status >= 400:
            raise OSError(f"the page answered {status}")
        text = data.get("markdown") or text
    text = text.strip()
    if len(text) < 3000 and BOT_CHECK.search(text.replace("\u2019", "'")):
        raise OSError("the site answered with a bot check instead of the page; use another source")
    if len(text) > args.max:
        text = text[:args.max] + f"\n[cut: {len(text)} characters in all; use --max for more]"
    return [text] if text else []


def hn(args):
    params = {"query": args.words, "tags": "story", "hitsPerPage": 15}
    if args.days:
        params["numericFilters"] = f"created_at_i>{int(time.time()) - args.days * 86400}"
    return [f"{h['created_at'][:10]}  {h.get('points') or 0} points, {h.get('num_comments') or 0} comments  "
            f"{h['title']}\n  https://news.ycombinator.com/item?id={h['objectID']}  {h.get('url') or ''}"
            for h in json.loads(get(HN + "/search", params))["hits"]]


def hn_thread(args):
    story = json.loads(get(f"{HN}/items/{int(args.id)}"))
    rows = [f"{story['created_at'][:10]}  {story['title']}\n  {clean(story.get('text'), 1500)}"]
    for c in [c for c in story["children"] if c.get("text")][:15]:
        rows.append(f"{c['created_at'][:10]}  {c['author']}: {clean(c['text'], 700)}\n"
                    f"  https://news.ycombinator.com/item?id={c['id']}")
    return rows


def subs(args):
    found = reddit_get("subreddits/search", {"subreddit_prefix": args.prefix, "limit": 10})
    return [f"r/{s['display_name']}  {s.get('subscribers') or 0} members" for s in found]


def reddit(args):
    """Word search on the archive times out, so read recent posts a page at a time and filter here."""
    since = (datetime.now(timezone.utc) - timedelta(days=args.days or 30)).strftime("%Y-%m-%d")
    words = args.words.lower().split()
    posts, before = {}, None
    for _ in range(6):
        params = {"subreddit": args.subreddit.removeprefix("r/"), "limit": 100, "sort": "desc", "after": since}
        if before:
            params["before"] = before
        try:
            batch = reddit_get("posts/search", params)
        except OSError:
            if not posts:
                raise
            print("[archive stopped answering; older posts are missing]", file=sys.stderr)
            break
        posts.update({p["id"]: p for p in batch})
        if len(batch) < 100:
            break
        before = int(batch[-1]["created_utc"])
        time.sleep(2)
    if posts:
        print(f"[read {len(posts)} posts back to {day(min(p['created_utc'] for p in posts.values()))}]",
              file=sys.stderr)
    hits = [p for p in posts.values()
            if all(w in f"{p['title']} {p.get('selftext') or ''}".lower() for w in words)]
    hits.sort(key=lambda p: p.get("num_comments") or 0, reverse=True)
    return [f"{day(p['created_utc'])}  {p.get('num_comments') or 0} comments  {p['title']}\n"
            f"  https://www.reddit.com{p['permalink']}\n  {clean(p.get('selftext'), 250)}" for p in hits[:15]]


def reddit_thread(args):
    found = re.search(r"/comments/([a-z0-9]+)", args.id)
    post_id = found.group(1) if found else args.id.removeprefix("t3_")
    post = reddit_get("posts/ids", {"ids": post_id})
    if not post:
        return []
    comments = []

    def walk(nodes):
        for node in nodes:
            item = node.get("data") or {}
            if node.get("kind") == "t1" and item.get("body") not in (None, "[deleted]", "[removed]"):
                comments.append(item)
            replies = item.get("replies")
            if isinstance(replies, dict):
                walk(replies.get("data", {}).get("children", []))

    try:
        walk(reddit_get("comments/tree", {"link_id": post_id, "limit": 200}))
    except OSError as error:
        print(f"[comments could not be read: {error}]", file=sys.stderr)
    comments.sort(key=lambda c: c.get("score") or 0, reverse=True)
    rows = [f"{day(post[0]['created_utc'])}  {post[0]['title']}\n  {clean(post[0].get('selftext'), 2000)}"]
    return rows + [f"{day(c['created_utc'])}  {c.get('score') or 0} points  u/{c['author']}: {clean(c['body'], 700)}\n"
                   f"  https://www.reddit.com{c.get('permalink') or ''}" for c in comments[:15]]


def github(args):
    found = json.loads(get(GITHUB + "/search/repositories", {"q": args.words, "per_page": 10}))["items"]
    return [f"{r['full_name']}  {r['stargazers_count']} stars, last change {r['pushed_at'][:10]}\n"
            f"  {r['html_url']}\n  {clean(r.get('description'), 200)}" for r in found]


def releases(args):
    found = json.loads(get(f"{GITHUB}/repos/{args.repo}/releases", {"per_page": 30}))
    full = [r for r in found if not r["prerelease"]] or found
    return [f"{r['published_at'][:10]}  {r['tag_name']}\n  {r['html_url']}\n  {clean(r.get('body'), 900)}"
            for r in full[:5]]


def issues(args):
    params = {"q": f"{args.words} repo:{args.repo} is:issue", "per_page": 10}
    return [f"{i['created_at'][:10]}  {i['state']}, {i['comments']} comments  {i['title']}\n  {i['html_url']}\n"
            f"  {clean(i.get('body'), 250)}" for i in json.loads(get(GITHUB + "/search/issues", params))["items"]]


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    for name, run, fields in (("web", web, ["words"]), ("page", page, ["url"]), ("hn", hn, ["words"]),
                              ("hn-thread", hn_thread, ["id"]), ("subs", subs, ["prefix"]),
                              ("reddit", reddit, ["subreddit", "words?"]), ("reddit-thread", reddit_thread, ["id"]),
                              ("github", github, ["words"]), ("releases", releases, ["repo"]),
                              ("issues", issues, ["repo", "words"])):
        command = commands.add_parser(name)
        command.set_defaults(run=run)
        for field in fields:
            if field.endswith("?"):
                command.add_argument(field[:-1], nargs="?", default="")
            else:
                command.add_argument(field)
        if name in ("web", "hn", "reddit"):
            command.add_argument("--days", type=int)
        if name == "page":
            command.add_argument("--max", type=int, default=15000)
    args = parser.parse_args()
    try:
        rows = args.run(args)
    except (OSError, ValueError, KeyError, TypeError, ET.ParseError, subprocess.TimeoutExpired) as error:
        sys.exit(f"{args.command} failed: {type(error).__name__}: {error}")
    print("\n\n".join(row.rstrip() for row in rows) if rows else "No results")


if __name__ == "__main__":
    main()
