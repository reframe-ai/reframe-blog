#!/usr/bin/env python3
"""Re:Frame Log 글 페이지·글 목록 생성기.

구조
  tools/meta_*.py   글 메타데이터 (slug, title, desc, category, date, read, keywords, tags, cta, thumb)
  tools/bodies/*.html  본문 (<div class="prose"> 안쪽만)
  posts.json        생성 결과 (build.py 가 sitemap.xml·feed.xml 을 만든다)
  index.html        글 목록 행 + Blog JSON-LD 갱신

사용법: python3 tools/generate.py && python3 build.py
"""

import json
import re
import sys
from pathlib import Path
from xml.sax.saxutils import escape

# Metadata is read locally. Do not produce bytecode files in the public tree.
sys.dont_write_bytecode = True

ROOT = Path(__file__).resolve().parent.parent
TOOLS = ROOT / "tools"
BASE = "https://blog.re-frame.kr"
CATEGORIES = ["AI 업무실무", "바이브코딩", "강의현장", "교육칼럼"]

# ---------------------------------------------------------------- 카드 썸네일
# 카드·대표 글과 공유 미리보기는 같은 이미지 파일을 사용한다.
THUMB_DIR = ROOT / "assets" / "thumbs"
THUMB_URL = "/assets/thumbs"

# 모노톤 로고 마크 (딥 차콜 + 화이트)
BRAND_SVG = """<svg class="brand-mark" viewBox="0 0 32 32" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
          <rect width="32" height="32" rx="7" fill="#161616" />
          <path d="M9 23V9h6.4c2.5 0 4.1 1.4 4.1 3.6 0 1.7-1 2.9-2.5 3.3l3 4.6h-2.9l-2.7-4.3h-2.6V23H9Zm2.8-6.6h3.4c1.1 0 1.8-.6 1.8-1.6s-.7-1.6-1.8-1.6h-3.4v3.2Z" fill="#FAFAFA" />
          <rect x="9" y="25" width="9" height="1.5" rx="0.75" fill="#9A9A9A" />
        </svg>"""


def attr(text):
    return escape(text, {'"': '&quot;'})


def thumbnail(slug):
    """Read the canvas size from the WebP header without installing Pillow."""
    with (THUMB_DIR / f"{slug}.webp").open("rb") as f:
        data = f.read(30)
    if len(data) < 25 or data[:4] != b"RIFF" or data[8:12] != b"WEBP":
        raise ValueError("WebP 파일을 확인하세요")
    fmt = data[12:16]
    if fmt == b"VP8X" and len(data) >= 30:
        w, h = (1 + int.from_bytes(data[i:i+3], "little") for i in (24, 27))
    elif fmt == b"VP8L" and data[20] == 0x2F:
        bits = int.from_bytes(data[21:25], "little")
        w, h = 1 + (bits & 0x3FFF), 1 + ((bits >> 14) & 0x3FFF)
    elif fmt == b"VP8 " and len(data) >= 30 and data[23:26] == b"\x9d\x01\x2a":
        w, h = (int.from_bytes(data[i:i+2], "little") & 0x3FFF for i in (26, 28))
    else:
        raise ValueError("WebP 크기를 확인할 수 없습니다")
    if not w or not h:
        raise ValueError("WebP 크기가 잘못되었습니다")
    return {"@type": "ImageObject", "url": f"{BASE}{THUMB_URL}/{slug}.webp",
            "width": w, "height": h}


def date_dot(d):
    y, m, dd = d.split("-")
    return f"{y}. {int(m)}. {int(dd)}"


def load_articles():
    import importlib.util

    items = []
    for p in sorted(TOOLS.glob("meta_*.py")):
        spec = importlib.util.spec_from_file_location(p.stem, p)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        items.extend(mod.ARTICLES)
    return items


def cover_attributes(a, *, card=False):
    """사진과 화면 캡처는 원래 비율로 보여 주고, 글에서는 색상도 유지한다."""
    if not a.get("original_cover"):
        return "", ""
    image = a["image"]
    ratio = f'{image["width"]} / {image["height"]}'
    wrapper = f' style="aspect-ratio: {ratio}"'
    picture = ' style="transform: none"' if card else ' style="filter: none"'
    return wrapper, picture


def post_html(a, related):
    wrapper, picture = cover_attributes(a)
    slug = a["slug"]
    url = f"{BASE}/posts/{slug}.html"
    image = a["image"]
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
            '<a class="cta-link" href="https://ai.re-frame.kr/#contact">기관 교육 문의하기</a>',
            '<a class="cta-link cta-link-ghost" href="https://edu.re-frame.kr/courses/">평생교육원 과정 보기</a>',
        ]

    more = "\n".join(
        f'            <li><a href="{r["slug"]}.html"><span class="more-cat">{escape(r["category"])}</span>'
        f'<span class="more-title">{escape(r["title"])}</span><span class="more-date">{date_dot(r["date"])}</span></a></li>'
        for r in related
    )

    return f"""<!doctype html>
<html lang="ko">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover" />

  <title>{escape(a['title'])} — Re:Frame Log</title>
  <meta name="description" content="{attr(a['desc'])}" />
  <meta name="author" content="박선례" />
  <meta name="keywords" content="{attr(a['keywords'])}" />
  <meta name="robots" content="index, follow, max-image-preview:large" />
  <meta name="color-scheme" content="light" />
  <link rel="canonical" href="{url}" />

  <meta property="og:type" content="article" />
  <meta property="og:site_name" content="Re:Frame Log" />
  <meta property="og:locale" content="ko_KR" />
  <meta property="og:title" content="{attr(a['title'])}" />
  <meta property="og:description" content="{attr(a['desc'])}" />
  <meta property="og:url" content="{url}" />
  <meta property="og:image" content="{image['url']}" />
  <meta property="og:image:type" content="image/webp" />
  <meta property="og:image:width" content="{image['width']}" />
  <meta property="og:image:height" content="{image['height']}" />
  <meta property="og:image:alt" content="{attr(a['title'])}" />
  <meta property="article:published_time" content="{a['date']}" />
  <meta property="article:section" content="{escape(a['category'])}" />

  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:title" content="{attr(a['title'])}" />
  <meta name="twitter:description" content="{attr(a['desc'])}" />
  <meta name="twitter:image" content="{image['url']}" />
  <meta name="twitter:image:alt" content="{attr(a['title'])}" />

  <link rel="icon" href="../assets/favicon.svg" type="image/svg+xml" />
  <link rel="alternate" type="application/rss+xml" title="Re:Frame Log RSS" href="../feed.xml" />

  <link rel="preconnect" href="https://cdn.jsdelivr.net" crossorigin />
  <link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css" />
  <link rel="stylesheet" href="../assets/style.css" />

  <script type="application/ld+json">
  {{
    "@context": "https://schema.org",
    "@type": "BlogPosting",
    "headline": {json.dumps(a['title'], ensure_ascii=False)},
    "description": {json.dumps(a['desc'], ensure_ascii=False)},
    "datePublished": "{a['date']}",
    "dateModified": "{a.get('modified', a['date'])}",
    "inLanguage": "ko-KR",
    "articleSection": {json.dumps(a['category'], ensure_ascii=False)},
    "keywords": {json.dumps(a['keywords'], ensure_ascii=False)},
    "image": {json.dumps(image, ensure_ascii=False)},
    "url": "{url}",
    "mainEntityOfPage": {{ "@type": "WebPage", "@id": "{url}" }},
    "author": {{
      "@type": "Person",
      "name": "박선례",
      "jobTitle": "AI 활용 전문 강사",
      "url": "https://ai.re-frame.kr/#ceo",
      "worksFor": {{ "@type": "Organization", "@id": "https://ai.re-frame.kr/#organization", "name": "주식회사 리프레임", "url": "https://ai.re-frame.kr/" }}
    }},
    "publisher": {{
      "@type": "Organization",
      "@id": "https://ai.re-frame.kr/#organization",
      "name": "주식회사 리프레임",
      "alternateName": "(주)리프레임",
      "url": "https://ai.re-frame.kr/"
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

  <header class="site-header">
    <div class="wrap site-header-inner">
      <a class="brand" href="../index.html" aria-label="Re:Frame Log 홈">
        {BRAND_SVG}
        <span class="brand-title">Re:Frame <span>Log</span></span>
      </a>
      <nav class="header-nav" aria-label="바로가기">
        <a class="nav-cta" href="https://ai.re-frame.kr/#contact">AI 교육 문의 →</a>
      </nav>
    </div>
  </header>

  <main id="main">
    <div class="wrap">
      <article class="article">
        <header class="article-head">
          <p class="article-meta"><span class="post-cat">{escape(a['category'])}</span><span aria-hidden="true">·</span><time datetime="{a['date']}">{date_dot(a['date'])}</time></p>
          <h1 class="article-title">{escape(a['title'])}</h1>
          <p class="article-lead">{escape(a['desc'])}</p>
          <div class="article-byline">
            <strong>박선례</strong>
            <span aria-hidden="true">·</span>
            <a href="https://ai.re-frame.kr/#ceo">주식회사 리프레임 대표</a>
            <span aria-hidden="true">·</span>
            <span>AI 교육 강사</span>
          </div>
        </header>

        <figure class="article-cover"{wrapper}>
          <img src="{THUMB_URL}/{slug}.webp" alt="{attr(a.get('cover_alt', a['title']))}"{picture} width="{image['width']}" height="{image['height']}" fetchpriority="high" decoding="async" />
        </figure>

        <div class="prose">
{{BODY}}
        </div>

        <div class="post-tags">
{tags}
        </div>

        <aside class="cta-box" aria-label="교육 문의">
          <div>
            <p class="cta-title">{cta_title}</p>
            <p class="cta-sub">{cta_sub}</p>
          </div>
          <div class="cta-links">
{chr(10).join('            ' + link for link in cta_links)}
          </div>
        </aside>

        <nav class="more-posts" aria-label="함께 읽으면 좋은 글">
          <h2>함께 읽으면 좋은 글</h2>
          <ul class="more-list">
{more}
          </ul>
        </nav>

        <p class="back-row"><a class="back-link" href="../index.html">← 글 목록으로</a></p>
      </article>
    </div>
  </main>

  <footer class="site-footer">
    <div class="wrap">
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
    </div>
  </footer>
</body>
</html>
"""


def card_html(a, lead=False):
    """글 목록의 가로 행 하나. 대표 글(lead)은 같은 행 구조에 크기만 살짝 크다."""
    wrapper, picture = cover_attributes(a, card=True)
    cls = "post-row post-row--lead" if lead else "post-row"
    loading = 'fetchpriority="high"' if lead else 'loading="lazy"'
    return f"""        <a class="{cls}" href="posts/{a['slug']}.html" data-cat="{attr(a['category'])}">
          <div class="post-info">
            <p class="post-meta"><span class="post-cat">{escape(a['category'])}</span><span aria-hidden="true">·</span><time datetime="{a['date']}">{date_dot(a['date'])}</time></p>
            <h2 class="post-title">{escape(a['title'])}</h2>
            <p class="post-excerpt">{escape(a['desc'])}</p>
            <span class="post-more">읽어보기 <span aria-hidden="true">→</span></span>
          </div>
          <div class="post-thumb"{wrapper}>
            <img src="{THUMB_URL}/{a['slug']}.webp" alt="{attr(a.get('cover_alt', a['title']))}"{picture} width="{a['image']['width']}" height="{a['image']['height']}" {loading} decoding="async" />
          </div>
        </a>"""


def main():
    articles = load_articles()
    seen = set()
    errors = []
    if sum(bool(a.get("featured")) for a in articles) != 1:
        errors.append("대표 글은 1편만 지정하세요")
    for a in articles:
        for k in ("slug", "title", "desc", "category", "date", "read", "keywords", "tags", "cta", "thumb"):
            if not a.get(k):
                errors.append(f"{a.get('slug', '?')}: '{k}' 없음")
        if not re.fullmatch(r"[a-z0-9-]+", a.get("slug", "")):
            errors.append(f"글 주소 확인 필요: {a.get('slug')}")
            continue
        if a["slug"] in seen:
            errors.append(f"글 주소 중복: {a['slug']}")
        seen.add(a["slug"])
        if a.get("category") not in CATEGORIES:
            errors.append(f"{a['slug']}: 카테고리 '{a.get('category')}' 오류")
        try:
            a["image"] = thumbnail(a["slug"])
        except (OSError, ValueError) as err:
            errors.append(f"assets/thumbs/{a['slug']}.webp: {err}")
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
                **({"modified": a["modified"]} if a.get("modified") else {}),
                "read": a["read"],
                **({"featured": True} if a.get("featured") else {}),
            }
            for a in articles
        ],
    }
    (ROOT / "posts.json").write_text(json.dumps(posts_json, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # index.html 글 목록 행 + JSON-LD
    index = (ROOT / "index.html").read_text(encoding="utf-8")
    ordered = [featured] + [a for a in articles if a["slug"] != featured["slug"]]
    rows = "\n\n".join(card_html(a, lead=(a["slug"] == featured["slug"])) for a in ordered)
    index, list_n = re.subn(
        r'<section class="post-list" id="postList" aria-label="글 목록">.*?</section>',
        lambda m: '<section class="post-list" id="postList" aria-label="글 목록">\n' + rows + '\n        </section>',
        index,
        count=1,
        flags=re.S,
    )
    index, count_n = re.subn(
        r'(<span class="list-count" id="postCount">)전체 글 \d+편(</span>)',
        lambda m: f"{m.group(1)}전체 글 {len(articles)}편{m.group(2)}",
        index,
    )
    if (list_n, count_n) != (1, 1):
        raise ValueError("index.html의 글 목록과 글 수 표시 위치를 확인하세요")
    ld_items = []
    for a in articles:
        ld_items.append(
            "      {\n"
            '        "@type": "BlogPosting",\n'
            f'        "headline": {json.dumps(a["title"], ensure_ascii=False)},\n'
            f'        "url": "{BASE}/posts/{a["slug"]}.html",\n'
            f'        "image": {json.dumps(a["image"], ensure_ascii=False)},\n'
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
