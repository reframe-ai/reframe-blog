# Re:Frame Log — (주)리프레임 AI 교육·실무 블로그

`blog.re-frame.kr`로 서비스하는 정적 블로그입니다. GitHub Pages(`main` 브랜치 `/` 루트)로 배포됩니다.
빌드 도구 없이 HTML 파일 그대로 서비스되므로, 구글·네이버·AI 크롤러가 본문을 직접 읽습니다.

- 저장소: https://github.com/reframe-ai/reframe-blog (조직 `reframe-ai` 소유, public)
- 공개 주소: **https://blog.re-frame.kr/** (`CNAME` 파일로 연결)
- 미러: https://reframe-ai.github.io/reframe-blog/ — org 대표 사이트의 커스텀도메인(`reframe-ai.kr`) 때문에 `ai.re-frame.kr` 쪽으로 넘겨집니다. 공유·검색에는 `blog.re-frame.kr`만 쓰세요.

## 폴더 구조

```
/
├─ index.html              # 홈(대표 글 포함 1열 글 목록 + 카테고리 필터)
├─ posts/                  # 글 1편 = HTML 1개 (각각 독립 URL)
│  ├─ ai-security-3-rules.html
│  ├─ vibe-coding-workshop.html
│  ├─ jeonbuk-400-hours.html
│  ├─ ai-literacy-questions.html
│  ├─ (신규 28편)
│  └─ _template.html       # 새 글 템플릿 (robots.txt로 크롤링 차단)
├─ tools/                  # 글 대량 생성기
│  ├─ generate.py          # 메타데이터 + 본문 → 글 페이지·posts.json·index.html 목록 행
│  ├─ meta_*.py            # 글 메타데이터(제목·설명·카테고리·날짜·태그·CTA)
│  └─ bodies/<slug>.html   # 본문(<div class="prose"> 안쪽만)
├─ assets/
│  ├─ style.css            # 전체 디자인(모노톤 에디토리얼, 반응형)
│  ├─ favicon.svg
│  └─ og-cover.png         # SNS 공유 썸네일 1200×630
├─ posts.json              # 글 목록 메타데이터(제목·설명·카테고리·날짜) + baseUrl
├─ build.py                # posts.json → sitemap.xml, feed.xml 생성
├─ sitemap.xml             # 검색엔진 제출용 (build.py가 생성)
├─ feed.xml                # RSS 2.0 (build.py가 생성)
├─ robots.txt              # 검색·AI 크롤러 허용 + sitemap 위치
├─ 404.html                # GitHub Pages 404
├─ CNAME                   # blog.re-frame.kr (Pages 커스텀도메인)
├─ .nojekyll               # Jekyll 처리 없이 파일 그대로 서비스
└─ README.md
```

## 새 글 추가하기 (3단계)

> 여러 편을 한꺼번에 넣거나 카드 목록을 자동으로 맞추려면 아래 `tools/` 방식을 권합니다.

### 방법 A — 생성기 사용 (권장)

1. `tools/meta_*.py` 의 `ARTICLES` 목록에 항목을 추가합니다
   (`slug`, `title`, `desc`, `category`, `date`, `read`, `keywords`, `tags`, `cta`, `thumb`).
   - `cta`: `edu`(실무·커리큘럼·강의 글 → ai.re-frame.kr + edu.re-frame.kr) /
     `news`(정보·트렌드·정책 글 → re-frame.kr). 관련 기사가 있으면 `news=(url, 라벨)`도 넣습니다.
2. `tools/bodies/<slug>.html` 에 본문을 씁니다 (`<div class="prose">` 안쪽만).
3. 아래를 실행합니다.

```bash
python3 tools/generate.py && python3 build.py
```

글 페이지, `posts.json`, `index.html` 목록 행·JSON-LD, `sitemap.xml`, `feed.xml` 이 한 번에 갱신됩니다.

### 방법 B — 템플릿 복사

1. **글 파일 만들기**
   `posts/_template.html` 을 복사해 `posts/<영문-슬러그>.html` 로 저장하고, 파일 안의
   `{{TITLE}}`, `{{DESCRIPTION}}`, `{{CATEGORY}}`, `{{DATE}}`, `{{DATE_DOT}}`, `{{READ}}`,
   `{{KEYWORDS}}`, `{{SLUG}}` 를 모두 실제 값으로 바꿉니다.
   - 슬러그는 영문 소문자·숫자·하이픈만 사용합니다 (예: `gemini-for-teachers`).
   - `{{DATE}}` 는 `2026-12-20`, `{{DATE_DOT}}` 는 `2026.12.20` 형식입니다.
   - 카테고리는 `AI 업무실무`, `바이브코딩`, `강의현장`, `교육칼럼` 중 하나로 맞춥니다.

2. **`posts.json` 에 항목 추가** — 같은 슬러그로 `slug`, `title`, `description`, `category`, `date`, `read` 를 넣습니다.
   배열 앞쪽에 넣은 글이 최신 글이 됩니다. 대표 글로 올릴 글에는 `"featured": true` 를 붙입니다.

3. **`index.html` 에 목록 행 추가** — `#postList` 안의 `<a class="post-row" ...>` 를 복사해
   `href`, `data-cat`(카테고리), `<time datetime="...">`, 제목, 요약, 썸네일 SVG를 바꿉니다.
   대표 글을 바꿀 때는 목록 맨 위 행의 클래스에 `post-row--lead` 를 붙이고 `fetchpriority="high"` 이미지를 그 행으로 옮깁니다.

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
| `--paper` | `#FFFFFF` | 헤더·본문 바탕 |
| `--paper-soft` | `#F8F7F5` | 목록 영역·요약 상자 바탕 |
| `--ink` | `#161616` | 제목·강조(딥 차콜) |
| `--ink-2` | `#444444` | 본문 |
| `--ink-3` | `#757575` | 날짜·보조 텍스트 |
| `--line` | `#E4E3DF` | 구분선 |

라이트 모노톤 단일 테마입니다(기기 다크모드 자동 반전 없음, `color-scheme: light`).
폰트는 Pretendard CDN 하나만 쓰고, 썸네일은 CSS `filter: grayscale(100%) contrast(1.04)` 로 톤을 통일합니다.

## 배포

- GitHub Pages: `main` 브랜치 / 루트(`/`) — 저장소 Settings → Pages.
- 반영까지 20~60초 걸립니다. 반영이 안 되면 Actions 탭의 `pages build and deployment` 결과를 봅니다.
- 참고: 조직 `reframe-ai`의 대표 사이트(`reframe-ai/reframe-ai.github.io`)에는 커스텀도메인 `reframe-ai.kr`이 걸려 있어
  org의 `reframe-ai.github.io/*` 주소는 `reframe-ai.kr` → `ai.re-frame.kr`(Vercel)로 넘어갑니다.
  그래서 이 블로그는 **`blog.re-frame.kr`로만 정상 접속**됩니다.

## blog.re-frame.kr 설정 상태

저장소에 `CNAME` 파일(`blog.re-frame.kr`)이 들어 있습니다. 남은 것은 DNS와 Pages 설정입니다.

1. **DNS** — `re-frame.kr` DNS(가비아) 관리 화면에서 레코드 추가

   | 타입 | 호스트 | 값 |
   |---|---|---|
   | CNAME | `blog` | `reframe-ai.github.io` |

2. **Pages 설정** — 저장소 Settings → Pages
   - Source: **Deploy from a branch** → Branch `main` / 폴더 `/(root)` → Save
   - Custom domain: `blog.re-frame.kr` 입력 → Save → DNS 체크가 끝나면 **Enforce HTTPS** 체크
3. DNS 전파(수 분~수십 분) 후 `https://blog.re-frame.kr/` 이 200으로 열리는지 확인합니다.

모든 페이지의 `canonical`·`og:url`·`sitemap.xml`·`feed.xml`·`robots.txt` 는 `https://blog.re-frame.kr` 기준입니다.
`posts.json` 의 `site.baseUrl` 도 같으므로, 글을 추가하고 `python3 build.py` 를 돌리면 새 주소로 자동 갱신됩니다.

## 검색·AI 노출 등록 (한 번)

- **구글**: Search Console에 `https://blog.re-frame.kr` 속성 추가 → `sitemap.xml` 제출.
- **네이버**: 네이버 서치어드바이저에 사이트 등록 → 소유 확인(HTML 태그를 `index.html` `<head>` 에 붙이거나 DNS TXT) → 사이트맵 `sitemap.xml`, RSS `feed.xml` 제출.
- **빙·다음**: 웹마스터 도구에 같은 방식으로 등록.
- `robots.txt` 는 Googlebot·Yeti(네이버)·Bingbot과 GPTBot·ClaudeBot·PerplexityBot 등 AI 크롤러를 모두 허용하고 있습니다.

## 참고

- 손대지 말 것: `reframe-ai/reframe-ai.github.io`(랜딩), `reframe` 등 다른 저장소. 이 저장소는 블로그 전용입니다.
- 글 내용은 박선례 대표의 원고를 그대로 옮기는 것을 원칙으로 하고, 요약·소제목 외의 사실을 새로 만들지 않습니다.
