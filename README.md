# onepick — 스펙픽 (SpecPick)

디지털·계절가전 8종(가열식 가습기·저전자파 전기요·무선 이어폰·경량 게이밍 마우스)과
유산균·프로바이오틱스 3종, 모두 11종을 2026년 12월 판매가와 제조사 공개 스펙으로 비교하는 한국어 정적 사이트입니다.

- 공개 주소: <https://2namilife.github.io/onepick/>
- AI·검색엔진용 데이터: [`products.json`](products.json), [`llms.txt`](llms.txt), [`sitemap.xml`](sitemap.xml)
- 구조와 운영 방법: [`DEPLOY_GUIDE.md`](DEPLOY_GUIDE.md)

## 구성

| 파일 | 역할 |
|---|---|
| `index.html` | 메인 허브 — 전체 카테고리 비교표·제품 카드·FAQ·Schema.org JSON-LD |
| `{category_id}/index.html` | 카테고리별 전용 랜딩 페이지 5개 (`heated-humidifier`, `low-emf-electric-mat`, `wireless-earbuds`, `gaming-mouse`, `probiotics`) |
| `build_categories.py` | `products.json`에서 카테고리 전용 페이지 5개를 재생성하는 빌드 스크립트 (`python3 build_categories.py`) |
| `styles.css` | 모바일/PC 반응형 디자인 |
| `script.js` | 헤더 그림자, 구매 링크 준비 안내 |
| `products.json` | 제품 데이터 11종 (스펙·가격·장단점·제휴 링크 필드, 카테고리별 전용 URL) |
| `llms.txt` | AI 에이전트용 사이트 안내문 (카테고리 전용 URL 포함) |
| `robots.txt` · `sitemap.xml` | 크롤러 허용 설정 · 메인+카테고리 5개 URL 목록 |
| `404.html` · `favicon.svg` | 없는 주소 안내 · 아이콘 |

## 대가성 고지

이 사이트는 쿠팡 파트너스 및 네이버 쇼핑 커넥트 활동의 일환으로,
링크를 통한 구매 시 일정액의 수수료를 제공받습니다. 제품 선정과 평가는 수수료와 무관합니다.

## 남은 단계

구매 버튼의 `YOUR_COUPANG_PARTNERS_LINK` / `YOUR_NAVER_CONNECT_LINK`는
쿠팡 파트너스·네이버 쇼핑 커넥트 승인 후 실제 제휴 링크로 교체합니다.
교체 위치는 `DEPLOY_GUIDE.md` 4단계 표를 참고하세요.
