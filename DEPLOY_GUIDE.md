# 배포 가이드 — 스펙픽 (onepick)

이 폴더(`ai-affiliate-site`)만 올리면 되는 **정적 사이트**입니다. 서버·DB·빌드 과정이 없습니다.

> **현재 상태 (2026-12-18 배포 완료)**
> - GitHub 저장소: <https://github.com/2namilife/onepick> (public, `main` 브랜치 루트에 배포)
> - 공개 주소: <https://2namilife.github.io/onepick/>
> - 사이트 이름(`스펙픽`)은 그대로 두고, 주소 이름만 `onepick`으로 정했습니다.
> - 파일을 고쳐서 다시 올리면 1~2분 안에 자동 반영됩니다 (아래 2-대안의 GitHub Pages 설정 참고).
> - 남은 일은 **4단계 제휴 링크 교체**뿐입니다 (쿠팡 파트너스·네이버 쇼핑 커넥트 승인 후).

## 0. 폴더 구성

| 파일 | 역할 |
|---|---|
| `index.html` | 비교 페이지 본문. 표·제품 카드·FAQ·JSON-LD |
| `styles.css` | 디자인 (모바일/PC 반응형) |
| `script.js` | 헤더 그림자, 플레이스홀더 링크 안내 (없어도 동작) |
| `products.json` | AI·에이전트용 제품 데이터 11종 (가전 8종 + 유산균 3종) |
| `llms.txt` | AI 안내문 (사이트 목적·카테고리·제품 요약) |
| `robots.txt` | 검색엔진·AI 크롤러 허용 |
| `sitemap.xml` | 검색엔진용 URL 목록 |
| `favicon.svg` | 사이트 아이콘 |
| `404.html` | 없는 주소 안내 페이지 |

## 1. 먼저 내 컴퓨터에서 열어보기

1. 폴더에서 `index.html`을 더블클릭합니다.
2. 구매 버튼을 누르면 "제휴 링크가 아직 설정되지 않았습니다"라는 안내가 뜹니다. **정상**입니다. 4단계에서 링크를 넣으면 사라집니다.

## 2. 무료 호스팅 — 현재는 GitHub Pages 사용 중

지금 사이트는 **GitHub Pages**로 서비스하고 있습니다. 아래는 다른 호스팅을 쓰거나 옮길 때 참고용입니다.

### 현재 구성: GitHub Pages

1. <https://github.com/2namilife/onepick> **Settings → Pages → Source: Deploy from a branch → Branch: `main` / `(root)`** 가 켜져 있습니다.
2. 공개 주소는 <https://2namilife.github.io/onepick/> 입니다. (`index.html`이 저장소 최상위에 있어야 함)
3. 파일을 고쳐 `main`에 올리면 자동으로 다시 배포됩니다.

### 대안: Cloudflare Pages

1. <https://dash.cloudflare.com> 에서 무료 가입합니다.
2. 왼쪽 메뉴 **Workers & Pages** → **Create** → **Pages** → **Upload assets** 를 고릅니다.
3. 프로젝트 이름을 `onepick`처럼 정합니다. 주소는 `onepick.pages.dev`가 됩니다.
4. `ai-affiliate-site` **폴더를 열고, 안에 있는 파일 전부**를 끌어다 놓습니다.
   - 폴더 자체를 올리면 `onepick/index.html`이 되어 404가 납니다. `index.html`이 최상위에 있어야 합니다.
5. **Deploy site** 를 누르고 주소를 확인합니다. 주소가 바뀌면 3단계의 주소를 그 주소로 다시 바꿔야 합니다.

> 나중에 파일을 고치면 **Create new deployment** 로 같은 파일을 다시 올리면 됩니다.
> GitHub에 올려 두고 자동 배포를 원하면 같은 화면의 **Connect to Git** 을 쓰면 됩니다.

## 3. 주소 — 적용 완료

배포 주소 `https://2namilife.github.io/onepick/` 를 모든 파일에 넣어 두었습니다. 다시 바꿀 일이 생기면 예전 예시 주소를 찾아 같은 방식으로 바꿉니다.

| 파일 | 바뀐 곳 (현재 값: `https://2namilife.github.io/onepick/`)
|---|---|
| `index.html` | `canonical`, `og:url`, JSON-LD의 `@id`·`url` 전부 |
| `robots.txt` | `Sitemap:` 줄 |
| `sitemap.xml` | `<loc>` |
| `llms.txt` | 모든 링크 |
| `products.json` | `site.url` |

> **주의**: GitHub Pages 프로젝트 주소(`아이디.github.io/저장소/`)에서는 이 폴더의 `robots.txt`가 `…/onepick/robots.txt`로만 열립니다. 크롤러는 도메인 최상위(`2namilife.github.io/robots.txt`)만 읽으므로 이 파일은 사실상 쓰이지 않습니다. 다만 robots.txt가 없으면 기본값이 "전부 허용"이라 검색·AI 크롤러 수집에는 문제가 없습니다. 최상위 robots.txt를 직접 관리하려면 `2namilife.github.io`라는 이름의 저장소(사용자 사이트)를 따로 만들어야 합니다.

예: 예전 예시 값 → `https://2namilife.github.io/onepick/`

## 4. 제휴 링크 교체 (수익 링크)

지금은 `YOUR_COUPANG_PARTNERS_LINK`, `YOUR_NAVER_CONNECT_LINK` 라는 자리표시자가 들어 있습니다.
**파트너스 승인 후** 아래 순서로 바꿉니다.

### 쿠팡 파트너스

1. <https://partners.coupang.com> 가입 → **활동 채널**에 내 사이트 주소 등록 → 승인 대기.
2. 승인 후 **링크 생성**에 쿠팡 상품 URL을 넣고 짧은 링크(`https://link.coupang.com/a/...`)를 복사합니다.
3. `index.html`에서 `YOUR_COUPANG_PARTNERS_LINK`를 찾아 제품별 링크로 바꿉니다. 아래 표의 주석 번호를 보면 순서를 알 수 있습니다.
4. `products.json`의 각 제품 `"coupang"` 값도 같은 링크로 바꿉니다.

> 승인 전에는 링크가 수익으로 연결되지 않습니다. 상품마다 링크를 따로 만들어야 하며, 한 링크를 다른 상품에 재사용하면 안 됩니다. 대가성 문구는 지우지 마세요.

### 네이버 쇼핑 커넥트

1. <https://shoppingconnect.naver.com> 에서 네이버 아이디로 신청 → 사이트 심사.
2. 승인 후 상품별 링크를 만들어 `YOUR_NAVER_CONNECT_LINK`와 `products.json`의 `"naver"` 값을 바꿉니다.

### 교체 위치표

| 번호 | 제품 | `index.html` 주석 |
|---|---|---|
| 1-1 / 1-2 | 조지루시 EE-DVH35K | `1-1`, `1-2` |
| 2-1 / 2-2 | 르젠 LZHD-H590 | `2-1`, `2-2` |
| 3-1 / 3-2 | 보국 BKB-1625S | `3-1`, `3-2` |
| 4-1 / 4-2 | 일월 IW-KM59S-ST | `4-1`, `4-2` |
| 5-1 / 5-2 | AirPods Pro 3 | `5-1`, `5-2` |
| 6-1 / 6-2 | Galaxy Buds3 Pro | `6-1`, `6-2` |
| 7-1 / 7-2 | G PRO X SUPERLIGHT 2 | `7-1`, `7-2` |
| 8-1 / 8-2 | Viper V3 Pro | `8-1`, `8-2` |

## 5. 구글 서치콘솔 등록

1. <https://search.google.com/search-console> → **속성 추가** → **URL 접두어**에 내 주소 입력.
2. 소유 확인에서 **HTML 태그**를 고르고, 받은 `<meta name="google-site-verification" ...>`를 `index.html`의 `</head>` 앞에 붙인 뒤 다시 배포 → **확인**.
3. **Sitemaps** 에 `sitemap.xml` 을 제출합니다.
4. **URL 검사** 에 홈 주소를 넣고 **색인 생성 요청**.
5. 구조화 데이터는 <https://validator.schema.org> 또는 **Rich Results Test** 에서 확인합니다. (Product·FAQ 항목이 잡혀야 정상)

## 6. 네이버 서치어드바이저 등록

1. <https://searchadvisor.naver.com> → **사이트 등록** → 내 주소 입력.
2. **사이트 소유 확인**: HTML 파일을 내려받아 사이트 최상위에 올리거나, 안내된 meta 태그를 `index.html`에 붙입니다.
3. **요청 → 사이트맵 제출** 에 `sitemap.xml` 을 넣습니다. `robots.txt`도 함께 확인됩니다.
4. **웹페이지 수집** 을 요청합니다.

## 7. 배포 후 체크리스트

- [ ] `내주소/robots.txt` 에 `GPTBot`, `OAI-SearchBot`, `PerplexityBot`, `ClaudeBot`, `Google-Extended`, `Yeti` 허용이 보인다
- [ ] `내주소/sitemap.xml` 이 열린다
- [ ] `내주소/products.json` 이 JSON으로 보인다
- [ ] `https://2namilife.github.io/onepick/` 과 `…/products.json`, `…/llms.txt`, `…/sitemap.xml`, `…/styles.css` 가 모두 열린다
- [ ] 모바일에서 표가 좌우로 넘어가고 카드가 1열로 쌓인다
- [ ] 구매 버튼이 실제 쿠팡/네이버 상품으로 이동한다
- [ ] 대가성 문구가 상단과 하단에 보인다
- [ ] Rich Results Test에서 Product/FAQ가 인식된다
- [ ] Cloudflare를 쓴다면 **Security → Bots** 에서 AI 크롤러 차단(Block AI bots)이 꺼져 있다

## 8. 운영 팁

- **가격 갱신**: 월 1회 이상. `products.json`의 `price.checked_at`과 `index.html` 카드의 "가격 확인" 날짜를 함께 바꿉니다.
- **제품 사진**: 지금은 저작권 문제를 피하려고 이미지를 넣지 않았습니다. 넣으려면 제조사·판매처의 허락이나 제휴 프로그램이 제공하는 이미지인지 먼저 확인하세요. (Google 상품 리치 결과는 이미지가 있어야 노출되므로, 이미지를 넣을 때 `Product` 스키마에 `image`도 함께 추가하세요.)
- **제품 추가**: `products.json`에 객체를 추가하고, `index.html`에 표 행·카드를 추가합니다. JSON-LD는 `<head>`의 `application/ld+json` 블록에 같은 내용을 추가하면 됩니다.
- **대가성 문구**: 쿠팡 파트너스·네이버 커넥트 모두 표시 의무가 있습니다. 상단·하단 문구를 유지하세요.

## 9. 자주 막히는 것

| 증상 | 원인과 해결 |
|---|---|
| 404 | `index.html`이 업로드 최상위에 없음. 폴더 안의 파일만 선택해 올리기 |
| 디자인이 안 나옴 | `styles.css` 파일명 대소문자 확인, 같은 위치에 있는지 확인 |
| 한글이 깨짐 | 파일을 UTF-8로 저장 |
| 구매 버튼이 안내만 띄움 | 플레이스홀더가 남아 있음 → 4단계 |
| 서치콘솔에서 sitemap 오류 | `sitemap.xml`의 주소가 실제 배포 주소인지 확인 |
| 표가 모바일에서 잘림 | 정상. 표 영역을 좌우로 넘기면 전체 열이 보임 |
