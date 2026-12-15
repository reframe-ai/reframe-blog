#!/usr/bin/env python3
"""Re:Frame Log 글 페이지·글 목록 생성기.

구조
  tools/meta_*.py   글 메타데이터 (slug, title, desc, category, date, read, keywords, tags, cta, thumb)
  tools/bodies/*.html  본문 (<div class="prose"> 안쪽만)
  posts.json        생성 결과 (build.py 가 sitemap.xml·feed.xml 을 만든다)
  index.html        글 목록 카드 + Blog JSON-LD 갱신

사용법: python3 tools/generate.py && python3 build.py
"""

import json
import re
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
TOOLS = ROOT / "tools"
BASE = "https://blog.re-frame.kr"
CATEGORIES = ["AI 업무실무", "바이브코딩", "강의현장", "교육칼럼"]

# ---------------------------------------------------------------- 카드 썸네일
# 카드·대표 글 썸네일은 assets/thumbs/{slug}.webp 이미지(800x500, 16:10)를 쓴다.
THUMB_DIR = ROOT / "assets" / "thumbs"
THUMB_URL = "/assets/thumbs"


def date_dot(d):
    y, m, dd = d.split("-")
    return f"{y}.{m}.{dd}"


def load_articles():
    import importlib.util

    items = []
    for p in sorted(TOOLS.glob("meta_*.py")):
        spec = importlib.util.spec_from_file_location(p.stem, p)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        items.extend(mod.ARTICLES)
    return items


def post_html(a, related):
    slug = a["slug"]
    url = f"{BASE}/posts/{slug}.html"
    tags = "\n".join(f'          <span class="post-tag">{escape(t)}</span>' for t in a["tags"])

    if a["cta"] == "news":
        cta_title = "이어서 읽을 이야기가 있습니다"
        cta_sub = "리프레임뉴스는 교육 정책·AI·지역의 배움 소식을 매일 전합니다"
        cta_links = ['<a class="cta-link" href="https://re-frame.kr">리프레임뉴스에서 보기</a>']
        if a.get("news"):
            nurl, nlabel = a["news"]
            cta_links.append(f'<a class="cta-link cta-link-ghost" href="{nurl}">{escape(nlabel)}</a>')
    else:
        cta_title = "기관·기업 맞춤형 AI 실무 교육이 필요하신가요?"
        cta_sub = "전북·전남권 출강과 커리큘럼 설계 · 평생교육원 정규 과정 안내"
        cta_links = [
            '<a class="cta-link" href="https://ai.re-frame.kr">리프레임 안내 보기</a>',
            '<a class="cta-link cta-link-ghost" href="https://edu.re-frame.kr">평생교육원 과정 보기</a>',
        ]

    more = "\n".join(
        f'            <li><a href="{r["slug"]}.html"><span class="more-cat">{escape(r["category"])}</span>'
        f'{escape(r["title"])}<span class="more-date">{date_dot(r["date"])}</span></a></li>'
        for r in related
    )

    return f"""<!doctype html>
<html lang="ko">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover" />

  <title>{escape(a['title'])} — Re:Frame Log</title>
  <meta name="description" content="{escape(a['desc'])}" />
  <meta name="author" content="박선례" />
  <meta name="keywords" content="{escape(a['keywords'])}" />
  <meta name="robots" content="index, follow, max-image-preview:large" />
  <link rel="canonical" href="{url}" />

  <meta property="og:type" content="article" />
  <meta property="og:site_name" content="Re:Frame Log" />
  <meta property="og:locale" content="ko_KR" />
  <meta property="og:title" content="{escape(a['title'])}" />
  <meta property="og:description" content="{escape(a['desc'])}" />
  <meta property="og:url" content="{url}" />
  <meta property="og:image" content="{BASE}/assets/og-cover.png" />
  <meta property="article:published_time" content="{a['date']}" />
  <meta property="article:section" content="{escape(a['category'])}" />

  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:title" content="{escape(a['title'])}" />
  <meta name="twitter:description" content="{escape(a['desc'])}" />
  <meta name="twitter:image" content="{BASE}/assets/og-cover.png" />

  <link rel="icon" href="../assets/favicon.svg" type="image/svg+xml" />
  <link rel="alternate" type="application/rss+xml" title="Re:Frame Log RSS" href="../feed.xml" />

  <link rel="preconnect" href="https://cdn.jsdelivr.net" crossorigin />
  <link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css" />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Hahmlet:wght@400;500;600&display=swap" />
  <link rel="stylesheet" href="../assets/style.css" />

  <script type="application/ld+json">
  {{
    "@context": "https://schema.org",
    "@type": "BlogPosting",
    "headline": {json.dumps(a['title'], ensure_ascii=False)},
    "description": {json.dumps(a['desc'], ensure_ascii=False)},
    "datePublished": "{a['date']}",
    "dateModified": "{a['date']}",
    "inLanguage": "ko-KR",
    "articleSection": {json.dumps(a['category'], ensure_ascii=False)},
    "keywords": {json.dumps(a['keywords'], ensure_ascii=False)},
    "url": "{url}",
    "mainEntityOfPage": {{ "@type": "WebPage", "@id": "{url}" }},
    "author": {{
      "@type": "Person",
      "name": "박선례",
      "jobTitle": "AI 활용 전문 강사",
      "worksFor": {{ "@type": "Organization", "name": "(주)리프레임", "url": "https://re-frame.kr" }}
    }},
    "publisher": {{
      "@type": "Organization",
      "name": "(주)리프레임",
      "url": "https://re-frame.kr",
      "founder": {{ "@type": "Person", "name": "박선례" }}
    }}
  }}
  </script>
  <script type="application/ld+json">
  {{
    "@context": "https://schema.org",
    "@type": "BreadcrumbList",
    "itemListElement": [
      {{ "@type": "ListItem", "position": 1, "name": "Re:Frame Log", "item": "{BASE}/" }},
      {{ "@type": "ListItem", "position": 2, "name": {json.dumps(a['category'], ensure_ascii=False)}, "item": "{BASE}/" }},
      {{ "@type": "ListItem", "position": 3, "name": {json.dumps(a['title'], ensure_ascii=False)} }}
    ]
  }}
  </script>
</head>
<body>
  <a class="skip-link" href="#main">본문으로 건너뛰기</a>

  <div class="wrap">
    <header class="masthead">
      <a class="brand" href="../index.html" aria-label="Re:Frame Log 홈">
        <svg class="brand-mark" viewBox="0 0 32 32" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
          <rect width="32" height="32" rx="8" fill="#1E4D40" />
          <path d="M9 23V9h6.4c2.5 0 4.1 1.4 4.1 3.6 0 1.7-1 2.9-2.5 3.3l3 4.6h-2.9l-2.7-4.3h-2.6V23H9Zm2.8-6.6h3.4c1.1 0 1.8-.6 1.8-1.6s-.7-1.6-1.8-1.6h-3.4v3.2Z" fill="#FAF9F6" />
          <rect x="9" y="25" width="9" height="1.6" rx="0.8" fill="#B85D3B" />
        </svg>
        <span class="brand-text">
          <span class="brand-title">Re:Frame <span>Log</span></span>
          <span class="brand-domain">blog.re-frame.kr</span>
        </span>
      </a>
      <nav class="masthead-nav" aria-label="바로가기">
        <a class="nav-cta" href="https://ai.re-frame.kr">AI 교육 문의 →</a>
      </nav>
    </header>

    <main id="main">
      <div class="back-row">
        <a class="back-btn" href="../index.html">← 전체 글 목록으로</a>
      </div>

      <article class="article-shell">
        <div class="hero-meta">
          <span class="tag">{escape(a['category'])}</span>
          <span>·</span>
          <time datetime="{a['date']}">{date_dot(a['date'])}</time>
          <span>·</span>
          <span>읽기 {a['read']}</span>
        </div>
        <h1 class="article-title">{escape(a['title'])}</h1>

        <div class="article-byline">
          <div class="avatar" aria-hidden="true">선</div>
          <div><strong>박선례</strong> · (주)리프레임 대표 · AI 활용 전문 강사</div>
        </div>

        <div class="prose">
{{BODY}}
        </div>

        <div class="post-tags">
{tags}
        </div>

        <div class="cta-box">
          <div>
            <div class="cta-title">{cta_title}</div>
            <div class="cta-sub">{cta_sub}</div>
          </div>
          <div class="cta-links">
{chr(10).join('            ' + link for link in cta_links)}
          </div>
        </div>

        <nav class="more-posts" aria-label="다른 글">
          <h2>다른 글</h2>
          <ul class="more-list">
{more}
          </ul>
        </nav>
      </article>
    </main>

    <footer class="site-footer">
      <div class="footer-line">
        <strong>(주)리프레임</strong>
        <span>·</span>
        <span>대표 박선례</span>
        <span>·</span>
        <span>AI 교육·실무 블로그 Re:Frame Log</span>
      </div>
      <div class="footer-links">
        <a href="https://ai.re-frame.kr">ai.re-frame.kr</a>
        <a href="https://edu.re-frame.kr">edu.re-frame.kr</a>
        <a href="https://re-frame.kr">re-frame.kr</a>
      </div>
      <p class="footer-note">© 2026 Re:Frame. All rights reserved.</p>
    </footer>
  </div>
</body>
</html>
"""


def card_html(a):
    return f"""        <a class="card" href="posts/{a['slug']}.html" data-cat="{escape(a['category'])}">
          <div class="card-thumb">
            <img src="{THUMB_URL}/{a['slug']}.webp" alt="{escape(a['title'])}" width="800" height="500" loading="lazy" decoding="async" />
          </div>
          <div class="card-meta">
            <span class="tag">{escape(a['category'])}</span>
            <span>·</span>
            <time datetime="{a['date']}">{date_dot(a['date'])}</time>
          </div>
          <h3 class="card-title">{escape(a['title'])}</h3>
          <p class="card-desc">{escape(a['desc'])}</p>
        </a>"""


def main():
    articles = load_articles()
    by_slug = {a["slug"]: a for a in articles}
    errors = []
    for a in articles:
        for k in ("slug", "title", "desc", "category", "date", "read", "keywords", "tags", "cta", "thumb"):
            if not a.get(k):
                errors.append(f"{a.get('slug', '?')}: '{k}' 없음")
        if a["category"] not in CATEGORIES:
            errors.append(f"{a['slug']}: 카테고리 '{a['category']}' 오류")
        if not (THUMB_DIR / f"{a['slug']}.webp").exists():
            errors.append(f"assets/thumbs/{a['slug']}.webp 없음")
        if not (TOOLS / "bodies" / f"{a['slug']}.html").exists():
            errors.append(f"bodies/{a['slug']}.html 없음")
    if errors:
        print("생성 중단:")
        for e in errors:
            print("  -", e)
        return 1

    articles.sort(key=lambda a: a["date"], reverse=True)
    featured = next(a for a in articles if a.get("featured"))

    # 글 페이지
    for a in articles:
        body = (TOOLS / "bodies" / f"{a['slug']}.html").read_text(encoding="utf-8").rstrip()
        same = [x for x in articles if x["category"] == a["category"] and x["slug"] != a["slug"]]
        other = [x for x in articles if x["category"] != a["category"] and x["slug"] != a["slug"]]
        pool = same + other
        related = []
        for x in pool:
            if len(related) == 3:
                break
            related.append(x)
        html = post_html(a, related).replace("{BODY}", body)
        (ROOT / "posts" / f"{a['slug']}.html").write_text(html, encoding="utf-8")

    # posts.json
    posts_json = {
        "site": {
            "title": "Re:Frame Log",
            "description": "공공기관·기업·학교 현장에서 검증한 AI 업무 실무, 바이브코딩, 강의 현장의 기록. (주)리프레임 박선례 대표가 쓰는 AI 교육 블로그.",
            "baseUrl": BASE,
            "language": "ko-KR",
        },
        "categories": CATEGORIES,
        "posts": [
            {
                "slug": a["slug"],
                "title": a["title"],
                "description": a["desc"],
                "category": a["category"],
                "date": a["date"],
                "read": a["read"],
                **({"featured": True} if a.get("featured") else {}),
            }
            for a in articles
        ],
    }
    (ROOT / "posts.json").write_text(json.dumps(posts_json, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # index.html 카드 + JSON-LD
    index = (ROOT / "index.html").read_text(encoding="utf-8")
    cards = "\n\n".join(card_html(a) for a in articles if a["slug"] != featured["slug"])
    index = re.sub(
        r'(<section class="grid" id="postGrid" aria-label="글 목록">\n).*?(\n      </section>)',
        lambda m: m.group(1) + cards + m.group(2),
        index,
        flags=re.S,
    )
    index = index.replace(
        '<span class="sec-count" id="postCount">4편</span>',
        f'<span class="sec-count" id="postCount">{len(articles)}편</span>',
    )
    ld_items = []
    for a in articles:
        ld_items.append(
            "      {\n"
            '        "@type": "BlogPosting",\n'
            f'        "headline": {json.dumps(a["title"], ensure_ascii=False)},\n'
            f'        "url": "{BASE}/posts/{a["slug"]}.html",\n'
            f'        "datePublished": "{a["date"]}",\n'
            f'        "description": {json.dumps(a["desc"], ensure_ascii=False)}\n'
            "      }"
        )
    index = re.sub(
        r'("blogPost": \[)\n.*?\n    \]',
        lambda m: m.group(1) + "\n" + ",\n".join(ld_items) + "\n    ]",
        index,
        flags=re.S,
    )
    (ROOT / "index.html").write_text(index, encoding="utf-8")

    counts = {c: sum(1 for a in articles if a["category"] == c) for c in CATEGORIES}
    print(f"글 {len(articles)}편 생성 — " + ", ".join(f"{c} {n}" for c, n in counts.items()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
