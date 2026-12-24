#!/usr/bin/env python3
"""Re:Frame Log 빌드 스크립트.

posts.json 을 읽어 sitemap.xml 과 feed.xml(RSS) 을 다시 만든다.
새 글을 추가할 때: posts/<slug>.html 작성 → posts.json 에 항목 추가 → `python3 build.py`

도메인이 blog.re-frame.kr 로 바뀌면 posts.json 의 site.baseUrl 값만 고치고 다시 실행하면 된다.
"""

import json
import sys
from datetime import datetime, timezone, timedelta
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent
KST = timezone(timedelta(hours=9))


def load():
    with open(ROOT / "posts.json", encoding="utf-8") as f:
        data = json.load(f)
    site = data["site"]
    posts = data["posts"]
    base = site["baseUrl"].rstrip("/")

    errors = []
    for p in posts:
        for key in ("slug", "title", "description", "category", "date"):
            if not p.get(key):
                errors.append(f"{p.get('slug', '?')}: '{key}' 값이 없습니다")
        target = ROOT / "posts" / f"{p['slug']}.html"
        if not target.exists():
            errors.append(f"posts/{p['slug']}.html 파일이 없습니다")
        try:
            datetime.strptime(p["date"], "%Y-%m-%d")
        except ValueError:
            errors.append(f"{p['slug']}: date 는 YYYY-MM-DD 형식이어야 합니다")
        if data.get("categories") and p.get("category") not in data["categories"]:
            errors.append(f"{p['slug']}: '{p.get('category')}' 는 categories 에 없는 카테고리입니다")
    if not any(p.get("featured") for p in posts):
        print("알림: featured 글이 없습니다 (index.html 대표 글과 맞춰 주세요)")

    posts.sort(key=lambda p: p["date"], reverse=True)
    return site, posts, base, errors


def write_sitemap(site, posts, base):
    newest = max(p.get("modified", p["date"]) for p in posts) if posts else datetime.now(KST).strftime("%Y-%m-%d")
    rows = [
        "  <url>",
        f"    <loc>{base}/</loc>",
        f"    <lastmod>{newest}</lastmod>",
        "    <changefreq>weekly</changefreq>",
        "    <priority>1.0</priority>",
        "  </url>",
    ]
    for p in posts:
        rows += [
            "  <url>",
            f"    <loc>{base}/posts/{p['slug']}.html</loc>",
            f"    <lastmod>{p.get('modified', p['date'])}</lastmod>",
            "    <changefreq>monthly</changefreq>",
            "    <priority>0.8</priority>",
            "  </url>",
        ]
    xml = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(rows)
        + "\n</urlset>\n"
    )
    (ROOT / "sitemap.xml").write_text(xml, encoding="utf-8")


def rfc822(date_str):
    dt = datetime.strptime(date_str, "%Y-%m-%d").replace(hour=9, tzinfo=KST)
    return dt.strftime("%a, %d %b %Y %H:%M:%S %z")


def write_feed(site, posts, base):
    items = []
    for p in posts:
        link = f"{base}/posts/{p['slug']}.html"
        items.append(
            "    <item>\n"
            f"      <title>{escape(p['title'])}</title>\n"
            f"      <link>{link}</link>\n"
            f"      <guid isPermaLink=\"true\">{link}</guid>\n"
            f"      <category>{escape(p['category'])}</category>\n"
            f"      <pubDate>{rfc822(p['date'])}</pubDate>\n"
            f"      <description>{escape(p['description'])}</description>\n"
            "    </item>"
        )
    last_build = rfc822(posts[0]["date"]) if posts else rfc822(datetime.now(KST).strftime("%Y-%m-%d"))
    xml = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">\n'
        "  <channel>\n"
        f"    <title>{escape(site['title'])} — (주)리프레임 AI 교육·실무 블로그</title>\n"
        f"    <link>{base}/</link>\n"
        f"    <description>{escape(site['description'])}</description>\n"
        f"    <language>{site.get('language', 'ko-KR')}</language>\n"
        f'    <atom:link href="{base}/feed.xml" rel="self" type="application/rss+xml" />\n'
        f"    <lastBuildDate>{last_build}</lastBuildDate>\n"
        + "\n".join(items)
        + "\n  </channel>\n</rss>\n"
    )
    (ROOT / "feed.xml").write_text(xml, encoding="utf-8")


def main():
    site, posts, base, errors = load()
    if errors:
        print("빌드 중단 — 다음을 고쳐 주세요:", file=sys.stderr)
        for e in errors:
            print("  -", e, file=sys.stderr)
        return 1
    write_sitemap(site, posts, base)
    write_feed(site, posts, base)
    print(f"sitemap.xml, feed.xml 생성 완료 — 글 {len(posts)}편, baseUrl {base}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
