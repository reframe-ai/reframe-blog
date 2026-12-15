# Re:Frame Log — (주)리프레임 AI 교육·실무 블로그

`blog.re-frame.kr`로 연결할 정적 블로그입니다. GitHub Pages(`main` 브랜치 `/` 루트)로 배포됩니다.
빌드 도구 없이 HTML 파일 그대로 서비스되므로, 구글·네이버·AI 크롤러가 본문을 직접 읽습니다.

- 저장소: https://github.com/reframe-ai/reframe-blog (조직 `reframe-ai` 소유, public)
- 현재 주소: https://reframe-ai.github.io/reframe-blog/
- 목표 주소: https://blog.re-frame.kr/ (DNS 연결 후)

## 폴더 구조

```
/
├─ index.html              # 홈(대표 글 + 카드 목록 + 카테고리 필터)
├─ posts/                  # 글 1편 = HTML 1개 (각각 독립 URL)
│  ├─ ai-security-3-rules.html
│  ├─ vibe-coding-workshop.html
│  ├─ jeonbuk-400-hours.html
│  ├─ ai-literacy-questions.html
│  └─ _template.html       # 새 글 템플릿 (사이트에는 링크되지 않음)
├─ assets/
│  ├─ style.css            # 전체 디자인(라이트/다크, 반응형)
│  ├─ favicon.svg
│  └─ og-cover.png         # SNS 공유 썸네일 1200×630
├─ posts.json              # 글 목록 메타데이터(제목·설명·카테고리·날짜)
├─ build.py                # posts.json → sitemap.xml, feed.xml 생성
├─ sitemap.xml             # 검색엔진 제출용 (build.py가 생성)
├─ feed.xml                # RSS 2.0 (build.py가 생성)
├─ robots.txt              # 검색·AI 크롤러 허용 + sitemap 위치
├─ 404.html                # GitHub Pages 404
├─ .nojekyll               # Jekyll 처리 없이 파일 그대로 서비스
└─ CNAME                   # blog.re-frame.kr 연결 시에만 추가 (아래 참고)
```

## 새 글 추가하기 (3단계)

1. **글 파일 만들기**
   `posts/_template.html` 을 복사해 `posts/<영문-슬러그>.html` 로 저장하고, 파일 안의
   `{{TITLE}}`, `{{DESCRIPTION}}`, `{{CATEGORY}}`, `{{DATE}}`, `{{DATE_DOT}}`, `{{READ}}`,
   `{{KEYWORDS}}`, `{{SLUG}}` 를 모두 실제 값으로 바꿉니다.
   - 슬러그는 영문 소문자·숫자·하이픈만 사용합니다 (예: `gemini-for-teachers`).
   - `{{DATE}}` 는 `2026-12-20`, `{{DATE_DOT}}` 는 `2026.12.20` 형식입니다.
   - 카테고리는 `AI 업무실무`, `바이브코딩`, `강의현장`, `교육칼럼` 중 하나로 맞춥니다.

2. **`posts.json` 에 항목 추가** — 같은 슬러그로 `slug`, `title`, `description`, `category`, `date`, `read` 를 넣고,
   맨 위(최신 글)에 두려면 배열 앞쪽에 넣습니다. 대표 글로 올릴 글에는 `"featured": true` 를 붙입니다.

3. **`index.html` 에 카드 추가** — `#postGrid` 안의 `<a class="card" ...>` 를 복사해
   `href`, `data-cat`(카테고리), `<time datetime="...">`, 제목, 요약, 썸네일 SVG를 바꿉니다.
   대표 글을 바꿀 때는 `#heroSection` 의 링크·제목·요약·`data-cat` 도 함께 바꿉니다.

마지막으로 아래를 실행하면 `sitemap.xml` 과 `feed.xml` 이 새 글에 맞게 다시 만들어집니다.

```bash
python3 build.py
```

`posts.json` 에 오타가 있거나 글 파일이 없으면 build.py가 무엇이 잘못됐는지 알려주고 멈춥니다.
그다음 커밋·푸시하면 1~2분 안에 사이트에 반영됩니다.

```bash
git add -A
git commit -m "글: 새 글 제목"
git push origin main
```

## 디자인 토큰

`assets/style.css` 맨 위 `:root` 변수만 바꾸면 전체 톤이 바뀝니다.

| 토큰 | 값 | 쓰임 |
|---|---|---|
| `--bg` | `#FAF9F6` | 웜 아이보리 배경 |
| `--accent` | `#1E4D40` | 딥 포레스트(브랜드 주색) |
| `--warm` | `#B85D3B` | 웜 브릭(강조) |
| `--ink` | `#16191D` | 본문 제목 |
| `--ink-2` | `#4A5058` | 본문 |
| `--line` | `#E6E3DC` | 구분선 |

`@media (prefers-color-scheme: dark)` 블록이 기기 다크모드에서 자동으로 색을 바꿉니다.
폰트는 Pretendard(본문) + Hahmlet(인용구) CDN을 그대로 사용합니다.

## 배포

- GitHub Pages: `main` 브랜치 / 루트(`/`) — 저장소 Settings → Pages 에서 확인.
- 배포 후 반영까지 20~60초 걸릴 수 있습니다. 반영이 안 되면 Actions 탭의 `pages build and deployment` 실행 결과를 봅니다.

## blog.re-frame.kr 연결 (DNS 준비 후)

지금은 도메인을 붙이지 않았기 때문에 `CNAME` 파일이 **없습니다.** DNS를 설정한 뒤에 아래 순서로 붙입니다.

1. 도메인 관리(가비아·후이즈 등 `re-frame.kr` DNS 관리 화면)에서 레코드 추가

   | 타입 | 호스트 | 값 |
   |---|---|---|
   | CNAME | `blog` | `reframe-ai.github.io` |

2. 저장소 루트에 `CNAME` 파일을 추가하고 내용을 한 줄로 저장

   ```
   blog.re-frame.kr
   ```

3. `posts.json` 의 `site.baseUrl` 을 `https://blog.re-frame.kr` 로 바꾸고 `python3 build.py` 실행
   → `sitemap.xml`, `feed.xml` 주소가 새 도메인으로 갱신됩니다.
4. 각 페이지의 `canonical` / `og:url` 주소에서 `https://reframe-ai.github.io/reframe-blog` 를
   `https://blog.re-frame.kr` 로 일괄 치환합니다.

   ```bash
   grep -rl "reframe-ai.github.io/reframe-blog" --include="*.html" . \
     | xargs sed -i 's#https://reframe-ai.github.io/reframe-blog#https://blog.re-frame.kr#g'
   # 404.html 은 절대경로(/reframe-blog/)를 쓰므로 함께 바꿉니다
   sed -i 's#/reframe-blog/#/#g' 404.html
   ```
5. Settings → Pages 에서 Custom domain `blog.re-frame.kr` 입력 → DNS 확인 후 **Enforce HTTPS** 체크.

## 검색·AI 노출 등록 (도메인 확정 후 한 번)

- **구글**: Search Console에 속성 추가 → `sitemap.xml` 제출.
- **네이버**: 네이버 서치어드바이저에 사이트 등록 → 소유 확인(HTML 태그를 `index.html` `<head>` 에 붙이거나 DNS TXT) → 사이트맵 `sitemap.xml`, RSS `feed.xml` 제출.
- **빙·다음**: 웹마스터 도구에 같은 방식으로 등록.
- `robots.txt` 는 Googlebot·Yeti(네이버)·Bingbot과 GPTBot·ClaudeBot·PerplexityBot 등 AI 크롤러를 모두 허용하고 있습니다.

## 참고

- 손대지 말 것: `reframe` 등 다른 저장소. 이 저장소는 블로그 전용입니다.
- 글 내용은 박선례 대표의 원고를 그대로 옮기는 것을 원칙으로 하고, 요약·소제목 외의 사실을 새로 만들지 않습니다.
