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
# 에디토리얼 톤(먹색·테라코타·연한 민트)만 쓰는 도형 모티프.
THUMBS = {
    "doc": """
      <rect x="40" y="28" width="240" height="146" rx="10" fill="none" stroke="#1E4D40" stroke-width="1.5" opacity="0.3" />
      <rect x="66" y="52" width="118" height="12" rx="4" fill="#1E4D40" opacity="0.8" />
      <rect x="66" y="80" width="188" height="7" rx="3.5" fill="#7A8089" opacity="0.4" />
      <rect x="66" y="96" width="156" height="7" rx="3.5" fill="#7A8089" opacity="0.4" />
      <rect x="66" y="112" width="172" height="7" rx="3.5" fill="#7A8089" opacity="0.4" />
      <rect x="66" y="138" width="64" height="16" rx="5" fill="#B85D3B" opacity="0.6" />""",
    "chart": """
      <rect x="56" y="130" width="34" height="40" rx="5" fill="#EBF2EF" stroke="#1E4D40" stroke-width="1.4" />
      <rect x="104" y="104" width="34" height="66" rx="5" fill="#1E4D40" opacity="0.75" />
      <rect x="152" y="76" width="34" height="94" rx="5" fill="#1E4D40" opacity="0.45" />
      <rect x="200" y="52" width="34" height="118" rx="5" fill="none" stroke="#B85D3B" stroke-width="1.6" />
      <path d="M60 118 L112 92 L160 66 L216 40" fill="none" stroke="#B85D3B" stroke-width="2" stroke-linecap="round" />""",
    "code": """
      <path d="M104 74 L74 100 L104 126" fill="none" stroke="#1E4D40" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" />
      <path d="M216 74 L246 100 L216 126" fill="none" stroke="#1E4D40" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" />
      <line x1="176" y1="64" x2="148" y2="136" stroke="#B85D3B" stroke-width="2.4" stroke-linecap="round" />""",
    "app": """
      <rect x="46" y="36" width="228" height="130" rx="10" fill="none" stroke="#1E4D40" stroke-width="1.5" opacity="0.35" />
      <line x1="46" y1="62" x2="274" y2="62" stroke="#1E4D40" stroke-width="1.5" opacity="0.35" />
      <circle cx="62" cy="49" r="3.2" fill="#B85D3B" />
      <circle cx="74" cy="49" r="3.2" fill="#7A8089" opacity="0.6" />
      <rect x="64" y="78" width="86" height="16" rx="5" fill="#1E4D40" opacity="0.75" />
      <rect x="64" y="104" width="190" height="8" rx="4" fill="#7A8089" opacity="0.35" />
      <rect x="64" y="122" width="132" height="8" rx="4" fill="#7A8089" opacity="0.35" />
      <rect x="64" y="142" width="72" height="14" rx="5" fill="#EBF2EF" stroke="#1E4D40" stroke-width="1.2" />""",
    "people": """
      <circle cx="104" cy="84" r="20" fill="#EBF2EF" stroke="#1E4D40" stroke-width="1.5" />
      <path d="M76 146 C76 122 92 112 104 112 C116 112 132 122 132 146" fill="none" stroke="#1E4D40" stroke-width="1.5" />
      <circle cx="176" cy="76" r="23" fill="#1E4D40" opacity="0.8" />
      <path d="M144 148 C144 120 162 108 176 108 C190 108 208 120 208 148" fill="none" stroke="#1E4D40" stroke-width="1.5" opacity="0.8" />
      <circle cx="240" cy="92" r="16" fill="none" stroke="#B85D3B" stroke-width="1.5" />
      <path d="M220 146 C220 128 231 120 240 120 C249 120 260 128 260 146" fill="none" stroke="#B85D3B" stroke-width="1.5" />""",
    "video": """
      <rect x="44" y="52" width="200" height="112" rx="10" fill="none" stroke="#1E4D40" stroke-width="1.5" opacity="0.4" />
      <path d="M118 88 L152 108 L118 128 Z" fill="#1E4D40" opacity="0.85" />
      <rect x="44" y="176" width="200" height="5" rx="2.5" fill="#7A8089" opacity="0.3" />
      <rect x="44" y="176" width="82" height="5" rx="2.5" fill="#B85D3B" opacity="0.8" />
      <rect x="254" y="52" width="22" height="112" rx="6" fill="none" stroke="#7A8089" stroke-width="1.2" opacity="0.5" />""",
    "check": """
      <rect x="70" y="46" width="26" height="26" rx="6" fill="#EBF2EF" stroke="#1E4D40" stroke-width="1.5" />
      <path d="M77 59 L83 65 L90 52" fill="none" stroke="#1E4D40" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" />
      <rect x="110" y="54" width="130" height="8" rx="4" fill="#7A8089" opacity="0.4" />
      <rect x="70" y="92" width="26" height="26" rx="6" fill="#EBF2EF" stroke="#1E4D40" stroke-width="1.5" />
      <path d="M77 105 L83 111 L90 98" fill="none" stroke="#1E4D40" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" />
      <rect x="110" y="100" width="104" height="8" rx="4" fill="#7A8089" opacity="0.4" />
      <rect x="70" y="138" width="26" height="26" rx="6" fill="none" stroke="#B85D3B" stroke-width="1.5" />
      <rect x="110" y="146" width="146" height="8" rx="4" fill="#7A8089" opacity="0.4" />""",
    "question": """
      <circle cx="160" cy="98" r="52" fill="none" stroke="#1E4D40" stroke-width="1.5" opacity="0.4" />
      <path d="M140 84 C140 68 156 62 165 72 C173 81 165 90 158 96 L158 104" fill="none" stroke="#1E4D40" stroke-width="2.6" stroke-linecap="round" />
      <circle cx="158" cy="122" r="4.4" fill="#B85D3B" />
      <circle cx="70" cy="52" r="5" fill="#7A8089" opacity="0.4" />
      <circle cx="250" cy="146" r="7" fill="#B85D3B" opacity="0.45" />""",
    "spark": """
      <circle cx="160" cy="100" r="26" fill="#1E4D40" opacity="0.8" />
      <g stroke="#1E4D40" stroke-width="1.6" stroke-linecap="round" opacity="0.5">
        <line x1="160" y1="40" x2="160" y2="60" />
        <line x1="160" y1="140" x2="160" y2="160" />
        <line x1="100" y1="100" x2="120" y2="100" />
        <line x1="200" y1="100" x2="220" y2="100" />
      </g>
      <g stroke="#B85D3B" stroke-width="1.6" stroke-linecap="round" opacity="0.7">
        <line x1="118" y1="58" x2="132" y2="72" />
        <line x1="202" y1="142" x2="188" y2="128" />
        <line x1="202" y1="58" x2="188" y2="72" />
        <line x1="118" y1="142" x2="132" y2="128" />
      </g>""",
    "shield": """
      <path d="M160 34 L214 54 V100 C214 132 190 154 160 166 C130 154 106 132 106 100 V54 Z" fill="none" stroke="#1E4D40" stroke-width="1.7" />
      <path d="M136 100 L154 118 L188 82" fill="none" stroke="#B85D3B" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" />""",
    "book": """
      <path d="M160 72 C140 58 110 54 84 58 V140 C110 136 140 140 160 154 C180 140 210 136 236 140 V58 C210 54 180 58 160 72 Z" fill="none" stroke="#1E4D40" stroke-width="1.6" />
      <line x1="160" y1="72" x2="160" y2="154" stroke="#B85D3B" stroke-width="1.6" />
      <line x1="98" y1="80" x2="142" y2="84" stroke="#7A8089" stroke-width="1.4" opacity="0.45" />
      <line x1="98" y1="98" x2="142" y2="102" stroke="#7A8089" stroke-width="1.4" opacity="0.45" />
      <line x1="178" y1="84" x2="222" y2="80" stroke="#7A8089" stroke-width="1.4" opacity="0.45" />""",
    "clock": """
      <circle cx="160" cy="100" r="52" fill="none" stroke="#1E4D40" stroke-width="1.6" opacity="0.5" />
      <line x1="160" y1="100" x2="160" y2="68" stroke="#1E4D40" stroke-width="2.2" stroke-linecap="round" />
      <line x1="160" y1="100" x2="190" y2="114" stroke="#B85D3B" stroke-width="2.2" stroke-linecap="round" />
      <circle cx="160" cy="100" r="4" fill="#1E4D40" />""",
    "search": """
      <circle cx="146" cy="90" r="38" fill="none" stroke="#1E4D40" stroke-width="1.6" opacity="0.55" />
      <line x1="174" y1="118" x2="208" y2="152" stroke="#B85D3B" stroke-width="2.6" stroke-linecap="round" />
      <rect x="130" y="78" width="34" height="7" rx="3.5" fill="#1E4D40" opacity="0.6" />
      <rect x="130" y="94" width="22" height="7" rx="3.5" fill="#7A8089" opacity="0.4" />""",
    "steps": """
      <rect x="64" y="130" width="60" height="26" rx="5" fill="#EBF2EF" stroke="#1E4D40" stroke-width="1.4" />
      <rect x="118" y="104" width="60" height="26" rx="5" fill="#1E4D40" opacity="0.4" />
      <rect x="172" y="78" width="60" height="26" rx="5" fill="#1E4D40" opacity="0.65" />
      <rect x="226" y="52" width="34" height="26" rx="5" fill="#B85D3B" opacity="0.75" />""",
    "chat": """
      <path d="M60 52 H206 A10 10 0 0 1 216 62 V116 A10 10 0 0 1 206 126 H108 L78 148 V126 H60 A10 10 0 0 1 50 116 V62 A10 10 0 0 1 60 52 Z" fill="none" stroke="#1E4D40" stroke-width="1.6" />
      <rect x="72" y="72" width="112" height="8" rx="4" fill="#7A8089" opacity="0.4" />
      <rect x="72" y="90" width="80" height="8" rx="4" fill="#7A8089" opacity="0.4" />
      <path d="M216 74 H250 A10 10 0 0 1 260 84 V126 A10 10 0 0 1 250 136 H232 L214 152 V136 H216" fill="none" stroke="#B85D3B" stroke-width="1.5" />""",
    "grid": """
      <rect x="62" y="44" width="60" height="56" rx="8" fill="#EBF2EF" stroke="#1E4D40" stroke-width="1.4" />
      <rect x="130" y="44" width="60" height="56" rx="8" fill="none" stroke="#1E4D40" stroke-width="1.4" opacity="0.6" />
      <rect x="198" y="44" width="60" height="56" rx="8" fill="#1E4D40" opacity="0.5" />
      <rect x="62" y="112" width="60" height="56" rx="8" fill="none" stroke="#B85D3B" stroke-width="1.5" />
      <rect x="130" y="112" width="60" height="56" rx="8" fill="none" stroke="#1E4D40" stroke-width="1.4" opacity="0.4" />
      <rect x="198" y="112" width="60" height="56" rx="8" fill="#EBF2EF" stroke="#1E4D40" stroke-width="1.4" />""",
}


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
    thumb = THUMBS[a["thumb"]].strip()
    return f"""        <a class="card" href="posts/{a['slug']}.html" data-cat="{escape(a['category'])}">
          <div class="card-thumb">
            <svg viewBox="0 0 320 200" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="{escape(a['title'])} 관련 그림">{thumb}
            </svg>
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
        if a["thumb"] not in THUMBS:
            errors.append(f"{a['slug']}: thumb '{a['thumb']}' 없음")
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
