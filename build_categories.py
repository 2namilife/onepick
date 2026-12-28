#!/usr/bin/env python3
"""onepick 카테고리 전용 랜딩 페이지 생성기.

`products.json`의 카테고리·제품·FAQ 데이터를 읽어
`{category_id}/index.html` (7개), `sitemap.xml`, `llms.txt`의 자동 블록,
`index.html`의 제휴 버튼 속성, `catalog-compact.json`(경량 AI 피드)을
재현 가능하게 동기화한다.

실행:
    python3 build_categories.py                 # 페이지·sitemap·llms·catalog-compact.json 갱신
    python3 build_categories.py --check-stale   # 14일 경과 가격·교체 필요 링크 리포트만 출력(파일 수정 없음)
        옵션: --json · --today YYYY-MM-DD · --stale-days N
"""

import html
import json
import re
import sys
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SITE_URL = "https://2namilife.github.io/onepick/"
TODAY = "2026-12-29"  # JSON-LD datePublished 기본값(사이트 내용 갱신일)
BRAND = "스펙픽(SpecPick)"
BRAND_FULL = "스펙픽(SpecPick) — onepick"

data = json.loads((ROOT / "products.json").read_text(encoding="utf-8"))
products_by_id = {p["id"]: p for p in data["products"]}
categories_by_id = {c["id"]: c for c in data["categories"]}
META_DATE = data["site"].get("meta_updated_at", TODAY)
PRICE_BASIS_DATE = data["site"].get("updated_at", TODAY)
LLMS_BEGIN = "<!-- AUTO:BEGIN build_categories.py -->"
LLMS_END = "<!-- AUTO:END build_categories.py -->"

COUPANG_LABEL = "오늘 쿠팡 로켓·실제가 확인"
NAVER_LABEL = "네이버 공식몰·혜택 확인"

DISCLOSURE_HTML = (
    '<strong>대가성 고지.</strong> 이 사이트는 '
    '<strong>쿠팡 파트너스 활동의 일환으로, 이에 따른 일정액의 수수료를 제공받습니다.</strong> '
    '또한 <strong>네이버 쇼핑 커넥트 활동의 일환으로</strong>, '
    '링크를 통한 구매가 이루어질 경우 일정액의 수수료를 제공받습니다. '
    '제품 선정과 평가는 수수료와 무관하게 공개된 스펙·가격을 기준으로 했으며, 순위를 돈으로 받지 않았습니다.'
)

FOOTER_HTML = """<footer class="site-footer">
  <div class="wrap">
    <div class="footer-top">
      <div>
        <p class="brand-name">스펙픽(SpecPick)</p>
        <p class="footer-desc">스펙픽(SpecPick) — onepick. 2026년 12월 기준 실제 판매가와 제조사 공개 스펙으로 비교한 디지털·계절가전·유산균·오메가3·스킨케어 가이드.</p>
      </div>
      <nav class="footer-nav" aria-label="바닥글 메뉴">
        <a href="../">전체 비교</a>
        <a href="../heated-humidifier/">가습기</a>
        <a href="../low-emf-electric-mat/">전기요</a>
        <a href="../wireless-earbuds/">이어폰</a>
        <a href="../gaming-mouse/">마우스</a>
        <a href="../probiotics/">유산균</a>
        <a href="../omega3/">오메가3</a>
        <a href="../skincare/">스킨케어</a>
        <a href="../products.json">products.json</a>
        <a href="../catalog-compact.json">catalog-compact.json</a>
        <a href="../llms.txt">llms.txt</a>
      </nav>
    </div>
    <div class="footer-legal">
      <p><strong>대가성 고지:</strong> 이 사이트는 쿠팡 파트너스 활동의 일환으로, 이에 따른 일정액의 수수료를 제공받습니다. 또한 네이버 쇼핑 커넥트 활동의 일환으로, 링크를 통한 구매 시 일정액의 수수료를 제공받습니다. 제품 선정과 평가는 수수료와 무관합니다.</p>
      <p>가격·스펙은 2026년 12월 10~29일 확인 기준이며, 판매처 사정에 따라 달라질 수 있습니다. 본 사이트의 정보는 구매 판단을 돕기 위한 참고 자료로, 제품의 성능을 보증하지 않습니다. 구매 전 판매처의 최신 정보와 제조사 설명서를 확인하세요.</p>
      <p>방문·클릭 통계: Google Analytics 4를 사용할 경우 익명 방문·제휴 버튼 클릭 분석 쿠키만 사용하며, 개인을 식별하는 정보는 수집하지 않습니다.</p>
      <p>© 2026 스펙픽(SpecPick) — onepick. 스펙과 가격의 출처는 각 제품 카드에 표기했습니다.</p>
    </div>
  </div>
</footer>"""

BRAND_SVG = """<svg class="brand-mark" viewBox="0 0 28 28" aria-hidden="true" focusable="false">
        <rect x="1" y="1" width="26" height="26" rx="7" fill="none" stroke="currentColor" stroke-width="2"/>
        <path d="M8 19V9h5.2a3.4 3.4 0 0 1 0 6.8H8" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
        <path d="M16.5 19l4.5-5" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
      </svg>"""

# 제품별 카드 표기(스펙 그리드·비교표 행·짧은 가격·브랜드 라벨)
PRODUCT_DISPLAY = {
    "heated-humidifier": {
        "zojirushi-ee-dvh35k": {
            "card_brand": "조지루시 · EE-DVH35K",
            "price_short": "약 28만원",
            "specs": [("물통", "4.0L"), ("최대 가습량", "370mL/h"), ("소비전력", "680W"), ("소음", "약 32dB"), ("무게", "2.8kg"), ("세척", "일체형·구연산")],
            "table": ["조지루시 EE-DVH35K", "약 28만원", "4.0L · 370mL/h", "680W · 약 32dB", "일체형 내솥 + 구연산", "조용함·관리 단순함 우선"],
        },
        "lezen-lzhd-h590": {
            "card_brand": "르젠 · LZHD-H590",
            "price_short": "약 21만원",
            "specs": [("물통", "4.0L · 316 스텐"), ("최대 가습량", "510mL/h"), ("소비전력", "800W (150~400W)"), ("무게", "3.51kg"), ("편의", "리모컨·1% 습도"), ("타이머", "1~7시간")],
            "table": ["르젠 LZHD-H590", "약 21만원", "4.0L · 510mL/h", "800W(단계 150~400W) · 비공개", "316 스텐 분리 + 자동세척", "가습량·세척 편의 우선"],
        },
    },
    "low-emf-electric-mat": {
        "bugok-bkb-1625s": {
            "card_brand": "보국전자 · BKB-1625S",
            "price_short": "약 7만원",
            "specs": [("크기", "100×180cm"), ("소비전력", "95W"), ("온도", "9단"), ("인증", "EMF 표기"), ("세탁", "워셔블·드럼"), ("안전", "과열방지")],
            "table": ["보국 BKB-1625S", "약 7만원", "싱글 100×180cm", "95W · 9단", "EMF 인증 표기", "인증·세밀 조절 우선"],
        },
        "ilwon-iw-km59s-st": {
            "card_brand": "일월 · IW-KM59S-ST",
            "price_short": "약 3만 4천원",
            "specs": [("크기", "90×180cm"), ("소비전력", "59W"), ("온도", "1~5단"), ("자동 꺼짐", "15시간"), ("세탁", "드럼세탁"), ("인증", "KC·전자파등록")],
            "table": ["일월 IW-KM59S-ST", "약 3만 4천원", "싱글 90×180cm", "59W · 1~5단", "전자파적합등록·KC", "전기요금·가격 우선"],
        },
    },
    "wireless-earbuds": {
        "apple-airpods-pro-3": {
            "card_brand": "Apple · AirPods Pro 3",
            "price_short": "출고가 36.9만 · 최저 29만",
            "specs": [("칩", "Apple H2"), ("배터리", "8시간 (ANC)"), ("케이스 포함", "24시간"), ("방수", "IP57"), ("무게", "5.55g"), ("블루투스", "5.3")],
            "table": ["AirPods Pro 3", "출고가 36.9만 · 최저 29만원대", "8시간 · 케이스 24시간", "IP57", "5.55g", "아이폰"],
        },
        "samsung-galaxy-buds3-fe": {
            "card_brand": "삼성전자 · SM-R420N",
            "price_short": "출고가 15.9만 · 최저 13만",
            "specs": [("배터리", "6시간 (ANC)"), ("케이스 포함", "24시간"), ("방수", "IP54"), ("무게", "5.0g"), ("코덱", "SSC·AAC"), ("블루투스", "5.4")],
            "table": ["Galaxy Buds3 FE", "출고가 15.9만 · 최저 13만원대", "6시간 · 케이스 24시간", "IP54", "5.0g", "갤럭시"],
        },
    },
    "gaming-mouse": {
        "logitech-g-pro-x-superlight-2": {
            "card_brand": "로지텍 G · MR0097",
            "price_short": "정가 219,000원 · 최저 14만원대",
            "specs": [("무게", "60g"), ("크기", "125×63.5×40mm"), ("센서", "HERO 2 · 44K DPI"), ("폴링", "최대 8,000Hz"), ("배터리", "95시간"), ("보증", "2년")],
            "table": ["G PRO X SUPERLIGHT 2", "정가 219,000원 · 최저 14만원대", "60g", "HERO 2 · 44,000 DPI · 888 IPS", "최대 8,000Hz", "95시간"],
        },
        "razer-viper-v3-pro": {
            "card_brand": "Razer · Viper V3 Pro",
            "price_short": "정가 239,000원 · 최저 13만원대",
            "specs": [("무게", "54g"), ("크기", "127.1×63.9×39.9mm"), ("센서", "Focus Pro 35K"), ("폴링", "최대 8,000Hz"), ("배터리", "95시간"), ("컨트롤", "8개")],
            "table": ["Razer Viper V3 Pro", "정가 239,000원 · 최저 13만원대", "54g", "Focus Pro 35K · 35,000 DPI · 750 IPS", "최대 8,000Hz (동글 동봉)", "95시간"],
        },
    },
    "probiotics": {
        "lactofit-gold": {
            "card_brand": "종근당건강 · 락토핏 생유산균 골드 (링크 쿠팡 80포)",
            "price_short": "18,500원",
            "specs": [("제형", "분말 스틱(1일 1포)"), ("구성", "50포(50일분) · 링크 상품 쿠팡 80포"), ("링크 가격", "쿠팡 80포 18,500원"), ("보장균수", "20억~40억 CFU"), ("아연", "2.55mg"), ("하루 비용", "약 231원"), ("섭취", "물 없이 그대로")],
            "table": ["락토핏 골드 (쿠팡 80포)", "18,500원 (231원)", "20억~40억 CFU", "분말 스틱", "아연 2.55mg", "가성비 입문"],
        },
        "lactofit-core": {
            "card_brand": "종근당건강 · 락토핏 생유산균 코어 (링크 쿠팡 60포)",
            "price_short": "10,990원",
            "specs": [("제형", "분말 스틱(1일 1포)"), ("구성", "60포(60일분) · 링크 상품 쿠팡 60포"), ("링크 가격", "쿠팡 60포 10,990원"), ("보장균수", "20억~40억 CFU"), ("코팅", "프롤린 위산 방어"), ("아연", "2.55mg"), ("하루 비용", "약 183원")],
            "table": ["락토핏 코어 (쿠팡 60포)", "10,990원 (183원)", "20억~40억 CFU (리뉴얼 40억)", "분말 스틱", "프롤린 위산 방어 코팅", "장 도달률 보강"],
        },
        "denps-denmark-probiotics": {
            "card_brand": "덴프스 · 덴마크 유산균이야기 60캡슐",
            "price_short": "23,300~28,000원",
            "specs": [("제형", "식물성 캡슐(1일 1캡슐)"), ("구성", "60캡슐(2개월분) · 링크 60캡슐 1개(쿠팡·네이버)"), ("링크 가격", "쿠팡 60캡슐 23,300~25,630원 · 네이버 1개+배송 28,000원"), ("하루 비용", "약 388~467원"), ("보장균수", "100억 CFU"), ("균주", "LGG® + BB-12®"), ("캡슐", "170mg 초소형"), ("탄수화물", "0g·당류 0g(0kcal)")],
            "table": ["덴마크 유산균이야기 (쿠팡·네이버 60캡슐 1개)", "23,300~28,000원 (388~467원)", "100억 CFU", "170mg 식물성 캡슐", "LGG®+BB-12®·당류 0g", "고함량 캡슐"],
        },
    },
    "omega3": {
        "promega-rtg-omega3-vitd": {
            "card_brand": "종근당건강 · 프로메가 알티지 오메가3 비타민D (링크 쿠팡 검색)",
            "price_short": "16,120~47,130원",
            "specs": [("제형", "rTG 장용성 캡슐(1일 2캡슐)"), ("구성", "430mg×60캡슐(30일분) · 링크 쿠팡 검색(1·3·6개)"), ("EPA+DHA", "500mg (1일 2캡슐)"), ("비타민", "비타민D 10µg · E 11mg"), ("하루 비용", "약 166~262원"), ("링크 가격", "다나와 3개 16,120원~·6개 29,920원~ · 토스 6개 47,130원")],
            "table": ["프로메가 알티지 오메가3 비타민D (쿠팡 검색)", "16,120~47,130원 (166~262원)", "500mg (1일 2캡슐)", "rTG 장용성 캡슐", "비타민D 10µg · 비타민E 11mg", "가성비·비타민D 동시"],
        },
        "koreaeundan-plant-rtg-memory": {
            "card_brand": "고려은단 · 식물성 퓨어 알티지 오메가3 기억력+ (링크 쿠팡 검색)",
            "price_short": "15,100~44,900원",
            "specs": [("제형", "식물성 rTG 캡슐(1일 2캡슐)"), ("구성", "600mg×60캡슐(30일분) · 링크 쿠팡 검색(1개·3개)"), ("EPA+DHA", "900mg (DHA 600mg 이상)"), ("원료", "미세조류(100% 식물성·비건)"), ("기능성", "기억력 개선 포함 4중"), ("하루 비용", "약 499~530원")],
            "table": ["고려은단 식물성 기억력+ (쿠팡 검색)", "15,100~44,900원 (499~530원)", "900mg (DHA 600mg+)", "식물성 rTG 캡슐", "미세조류·4중 기능성", "고함량·식물성"],
        },
        "drlin-supercritical-rtg-omega3": {
            "card_brand": "닥터린 · 초임계 알티지(rTG) 오메가3 (링크 쿠팡 검색)",
            "price_short": "7,470~11,200원",
            "specs": [("제형", "초임계 rTG 캡슐(1일 1캡슐)"), ("구성", "1,025mg×30캡슐(30일분) · 링크 쿠팡 검색(1개)"), ("EPA+DHA", "600mg (1일 1캡슐)"), ("비타민", "비타민D 10µg · E 11mg"), ("추출", "초임계 CO2(무용매)"), ("하루 비용", "약 249~373원")],
            "table": ["닥터린 초임계 rTG (쿠팡 검색)", "7,470~11,200원 (249~373원)", "600mg (1일 1캡슐)", "초임계 rTG 캡슐", "1일 1캡슐·비타민D 10µg", "하루 1캡슐 입문"],
        },
    },
    "skincare": {
        "physiogel-dmt-facial-cream": {
            "card_brand": "피지오겔 · DMT 페이셜 크림 150ml",
            "price_short": "21,880원",
            "specs": [("용량·구성", "150ml 1개(쿠팡)"), ("링크 가격", "쿠팡 21,880원"), ("100ml당", "쿠팡 14,587원"), ("향·알코올", "무향 · 무알코올"), ("보습 성분", "시어버터·스쿠알란·세라마이드NP"), ("보습 표기", "최대 72시간(제조사)")],
            "table": ["피지오겔 DMT 페이셜 크림 150ml", "21,880원 (14,587원)", "150ml 1개", "무향·무알코올 · 세라마이드NP", "건조·민감성", "대용량 장벽"],
        },
        "torriden-divein-soothing-cream": {
            "card_brand": "토리든 · 다이브인 수딩 크림 (튜브형) 100ml",
            "price_short": "15,680원",
            "specs": [("용량·구성", "쿠팡 수딩 크림 100ml 1개"), ("링크 가격", "쿠팡 15,680원"), ("100ml당", "쿠팡 15,680원"), ("핵심 성분", "저분자 히알루론산"), ("표시 특징", "피부진정·유수분밸런스·고보습"), ("평점·리뷰", "쿠팡 5.0·3,265건")],
            "table": ["토리든 다이브인 수딩 크림 100ml", "15,680원 (15,680원)", "100ml 1개", "저분자 히알루론산 · 피부진정", "수부지·민감성", "수분·진정"],
        },
        "aestura-atobarrier365-cream": {
            "card_brand": "에스트라 · 아토베리어365 크림 80ml",
            "price_short": "27,970~28,500원",
            "specs": [("용량·구성", "쿠팡 80ml 1개"), ("링크 가격", "쿠팡 27,970~28,500원"), ("100ml당", "쿠팡 34,963~35,625원"), ("핵심 성분", "고밀도 세라마이드 캡슐"), ("피부 타입", "건성·민감성"), ("평점·리뷰", "공식 브랜드스토어 4.88·33,843건(12-22)")],
            "table": ["에스트라 아토베리어365 크림 80ml", "27,970~28,500원 (34,963~35,625원)", "80ml 1개", "고밀도 세라마이드 캡슐", "건성·민감성", "민감성 장벽"],
        },
    },
}

# 카테고리별 페이지 카피·구성
CATEGORY_CONFIG = {
    "heated-humidifier": {
        "num": "01",
        "anchor": "humidifier",
        "nav_label": "가습기",
        "headline": "가열식 가습기 2종,<br class=\"br-mobile\"> 스펙만 보고 고르세요.",
        "title": "가열식 가습기 비교 2026 — 조지루시 EE-DVH35K vs 르젠 LZHD-H590 | 스펙픽(SpecPick) — onepick",
        "description": "스펙픽(SpecPick) — 2026년 12월 실제 판매가와 제조사 공개 스펙으로 가열식 가습기 2종(조지루시 EE-DVH35K·르젠 LZHD-H590)을 비교합니다. 4L 물통, 최대 가습량 370 vs 510mL/h, 소비전력·소음·세척 방식과 한 달 전기요금까지 한눈에.",
        "og_title": "가열식 가습기 비교 2026 — 조지루시 EE-DVH35K vs 르젠 LZHD-H590",
        "og_description": "조지루시 EE-DVH35K(약 32dB·370mL/h)와 르젠 LZHD-H590(510mL/h·분리 세척)을 실제 판매가와 스펙으로 비교. 월 전기요금까지.",
        "twitter_title": "가열식 가습기 비교 2026 — 스펙픽(SpecPick)",
        "twitter_description": "조지루시 vs 르젠 가열식 가습기 2종을 실제 가격·소음·가습량·세척·전기요금으로 비교.",
        "lede_html": "겨울 건조한 침실·거실을 위한 <strong>가열식 가습기 2종</strong>을 골라 제조사 공개 스펙과 실제 판매가로 비교했습니다. 물을 끓여 수증기를 내보내는 가열식의 위생 관리 장점과 680~800W 소비전력, 소음, 세척 방식까지 숫자 그대로 적었습니다.",
        "chips": ["가격 확인 2026. 12. 10~21", "가열식 가습기 2종", "제조사 스펙 · 판매처 상품정보 기준"],
        "answer_html": "<strong>한 줄 답:</strong> 침실에서 조용하고 관리가 단순한 쪽은 <strong>조지루시 EE-DVH35K</strong>, 넓은 거실에서 가습량과 가격을 함께 보면 <strong>르젠 LZHD-H590</strong>입니다. 둘 다 물을 끓여 수증기를 내보내는 가열식이라 물통·분무 위생 관리가 단순하지만, 소비전력이 680~800W로 큽니다.",
        "verdict": [
            {"cat": "침실·아기방 (조용함·관리 단순)", "href": "#zojirushi-ee-dvh35k", "pick": "조지루시 EE-DVH35K", "detail": "4.0L · 370mL/h · 약 32dB"},
            {"cat": "거실·넓은 방 (가습량·가성비)", "href": "#lezen-lzhd-h590", "pick": "르젠 LZHD-H590", "detail": "4.0L · 510mL/h · 분리 세척"},
        ],
        "table_caption": "가열식 가습기 2종 비교 (가격 2026-12-21 확인)",
        "table_columns": ["모델", "가격대", "물통 · 최대 가습량", "소비전력 · 소음", "세척", "한 줄 평가"],
        "note_title": "가열식 가습기 전기요금, 숫자로 보면",
        "note_html": "르젠 LZHD-H590 강 단계 400W로 <strong>하루 8시간 × 30일</strong>이면 96kWh입니다. 주택용 저압 1단계 120원/kWh 기준 약 <strong>11,500원</strong>, 월 200kWh를 넘겨 2단계(214.6원/kWh)가 붙으면 약 <strong>20,600원</strong>입니다. 조지루시는 가습 중 최대 328W라 같은 조건에서 약 9,400~17,000원으로 조금 적습니다. 누진 단계에 따라 달라지는 값입니다.",
        "faq_order": [
            {"q": "조지루시 EE-DVH35K와 르젠 LZHD-H590, 무엇이 다른가요?", "a": "조지루시 EE-DVH35K는 4.0L·370mL/h(강)·680W(가습 중 최대 328W)·약 32dB·2.8kg의 일체형 내솥·구연산 세척 모델로 약 28만원입니다. 르젠 LZHD-H590은 4.0L 316 스테인리스 분리 내솥·510mL/h·정격 800W(단계별 150/250/400W)·3.51kg·리모컨·1% 단위 희망 습도·1~7시간 타이머를 갖춘 약 21만원 모델입니다. 조용한 침실에는 조지루시, 넓은 방의 가습량과 세척 편의에는 르젠이 맞습니다."},
            0,
            16,
            17,
            4,
            8,
        ],
    },
    "low-emf-electric-mat": {
        "num": "02",
        "anchor": "mat",
        "nav_label": "전기요",
        "headline": "저전자파 전기요·탄소매트 2종,<br class=\"br-mobile\"> 스펙만 보고 고르세요.",
        "title": "저전자파 전기요·탄소매트 비교 2026 — 보국 BKB-1625S vs 일월 IW-KM59S-ST | 스펙픽(SpecPick) — onepick",
        "description": "스펙픽(SpecPick) — 2026년 12월 실제 판매가와 인증 정보로 저전자파 전기요·탄소매트 2종을 비교합니다. 보국 BKB-1625S(EMF 인증 표기·95W·9단·워셔블)와 일월 IW-KM59S-ST(59W·1~5단·15시간 자동 꺼짐·3만원대)의 크기·소비전력·전기요금·세탁까지.",
        "og_title": "저전자파 전기요·탄소매트 비교 2026 — 보국 BKB-1625S vs 일월 IW-KM59S-ST",
        "og_description": "EMF 인증 표기·9단 보국(약 7만원)과 59W·3만원대 일월 전기요를 실제 판매가·소비전력·인증으로 비교.",
        "twitter_title": "저전자파 전기요 비교 2026 — 스펙픽(SpecPick)",
        "twitter_description": "보국 BKB-1625S와 일월 IW-KM59S-ST의 전자파 인증, 소비전력, 세탁, 월 전기요금 비교.",
        "lede_html": "전기요금과 전자파를 함께 낮추려는 분들을 위해 <strong>저전자파 전기요·탄소매트 2종</strong>을 골라 제조사 공개 스펙과 실제 판매가로 나란히 비교했습니다. EMF 인증과 전자파적합등록의 차이, 소비전력과 세탁 방식까지 그대로 적었습니다.",
        "chips": ["가격 확인 2026. 12. 17~21", "저전자파 전기요 2종", "제조사 스펙 · 판매처 상품정보 기준"],
        "answer_html": "<strong>한 줄 답:</strong> EMF 인증과 9단 조절을 함께 챙기려면 <strong>보국 BKB-1625S</strong>(약 7만원), 전기요금을 최소로 줄이는 1인용 보조 난방은 <strong>일월 IW-KM59S-ST</strong>(59W, 3만원대)입니다. 한국소비자원이 시험한 탄소매트 10종은 모두 전자파·감전 기준을 통과했고, 차이는 소비전력과 표면 온도에서 났습니다.",
        "verdict": [
            {"cat": "EMF 인증·9단 세밀 조절", "href": "#bugok-bkb-1625s", "pick": "보국 BKB-1625S", "detail": "싱글 100×180cm · 95W · 약 7만원"},
            {"cat": "전기요금 최소·1인 보조 난방", "href": "#ilwon-iw-km59s-st", "pick": "일월 IW-KM59S-ST", "detail": "싱글 90×180cm · 59W · 약 3.4만원"},
        ],
        "table_caption": "저전자파 전기요 2종 비교 (가격 2026-12-21 확인)",
        "table_columns": ["모델", "가격대", "크기", "소비전력", "인증", "한 줄 평가"],
        "note_title": "EMF 인증과 전자파적합등록은 다릅니다",
        "note_html": "<strong>EMF 인증</strong>은 한국기계전기전자시험연구원이 전기장 10V/m·자기장 2mG 이하일 때 주는 민간 인증으로 법정 기준보다 훨씬 엄격합니다. <strong>전자파적합등록</strong>은 국내 판매에 필요한 법정 등록입니다. 상품명에 “전자파 없는”이라고 적혀 있어도 인증서가 있는지 따로 확인하세요. 매트 표면이 조절기보다 전자파가 높게 측정되므로, 이불을 한 겹 깔고 쓰면 더 안심됩니다.",
        "faq_order": [
            {"q": "보국 BKB-1625S와 일월 IW-KM59S-ST의 차이는?", "a": "보국 BKB-1625S는 싱글 100×180cm·95W·9단 조절·EMF 인증 표기·워셔블(드럼세탁) 모델로 약 7만원이고, 일월 IW-KM59S-ST는 싱글 90×180cm·59W·1~5단·15시간 자동 꺼짐·전자파적합등록(R-R-UTe-IWGML-KM59S)·KC 안전인증(HJ070106-24001) 모델로 3만 4천~5만원입니다. 전자파 인증 표기와 세밀한 온도 조절은 보국, 가장 낮은 소비전력과 가격은 일월이 앞섭니다."},
            1,
            18,
            19,
            8,
        ],
    },
    "wireless-earbuds": {
        "num": "03",
        "anchor": "earbuds",
        "nav_label": "이어폰",
        "headline": "무선 이어폰 2종,<br class=\"br-mobile\"> 폰 생태계부터 고르세요.",
        "title": "무선 이어폰 비교 2026 — AirPods Pro 3 vs 갤럭시 버즈3 FE | 스펙픽(SpecPick) — onepick",
        "description": "스펙픽(SpecPick) — 아이폰이면 AirPods Pro 3, 갤럭시면 갤럭시 버즈3 FE. 2026년 12월 실제 판매가와 제조사 스펙으로 배터리(8시간 vs 6시간), 방수(IP57 vs IP54), 무게, 코덱과 생태계 기능을 비교합니다.",
        "og_title": "무선 이어폰 비교 2026 — AirPods Pro 3 vs 갤럭시 버즈3 FE",
        "og_description": "아이폰용 AirPods Pro 3(8시간·IP57)과 갤럭시용 버즈3 FE(13만원대·ANC)를 실제 판매가·배터리·방수로 비교.",
        "twitter_title": "무선 이어폰 비교 2026 — 스펙픽(SpecPick)",
        "twitter_description": "AirPods Pro 3 vs 갤럭시 버즈3 FE — 배터리, 방수, 무게, 가격으로 나에게 맞는 이어폰 찾기.",
        "lede_html": "아이폰과 갤럭시 사용자를 위한 <strong>무선 이어폰 2종</strong>을 제조사 공개 스펙과 실제 판매가로 비교했습니다. 배터리, 방수 등급, 무게, 코덱과 생태계 전용 기능까지 숫자 그대로 적었습니다.",
        "chips": ["가격 확인 2026. 12. 18~21", "무선 이어폰 2종", "제조사 스펙 · 판매처 상품정보 기준"],
        "answer_html": "<strong>한 줄 답:</strong> 폰 생태계가 답을 가릅니다. 아이폰이면 <strong>AirPods Pro 3</strong>(단독 8시간·IP57·심박·번역), 갤럭시면 <strong>Galaxy Buds3 FE</strong>(SSC·AI 통역·13만원대 가성비)입니다. 서로 다른 OS에 연결하면 듣기·통화만 되거나 코덱 이점이 사라집니다.",
        "verdict": [
            {"cat": "아이폰 (공간 음향·번역·청력)", "href": "#apple-airpods-pro-3", "pick": "AirPods Pro 3", "detail": "단독 8시간(ANC) · IP57 · 출고가 369,000원"},
            {"cat": "갤럭시·가성비 (ANC·통역)", "href": "#samsung-galaxy-buds3-fe", "pick": "갤럭시 버즈3 FE", "detail": "6시간(ANC) · IP54 · 출고가 159,000원"},
        ],
        "table_caption": "무선 이어폰 2종 비교 (가격 2026-12-21 확인)",
        "table_columns": ["모델", "가격", "배터리 (ANC)", "방수", "무게", "잘 맞는 폰"],
        "note_title": "폰 생태계가 기능을 가릅니다",
        "note_html": "아이폰을 쓰면 <strong>AirPods Pro 3</strong>의 심박 측정·실시간 번역·청력 테스트·보청기 기능을 그대로 쓸 수 있지만, 안드로이드에서는 듣기·통화만 됩니다. 갤럭시를 쓰면 <strong>갤럭시 버즈3 FE</strong>의 SSC 코덱·갤럭시 AI 통역·오토 스위치가 동작하지만, 아이폰에서는 전용 기능이 제한됩니다. 서로 다른 OS에 연결하면 코덱 이점이 사라지므로 폰과 같은 제조사 제품을 먼저 보세요.",
        "faq_order": [
            2,
            20,
            21,
            {"q": "에어팟 프로 3와 버즈3 FE의 배터리·방수 차이는?", "a": "AirPods Pro 3는 이어버드 단독 최대 8시간(ANC 켬), 케이스 포함 최대 24시간, 이어버드와 충전 케이스 모두 IP57입니다. 삼성 갤럭시 버즈3 FE는 이어버드 6시간(ANC 켬)·8.5시간(ANC 끔), 케이스 포함 24시간(ANC 켬)·30시간(ANC 끔)이고, 이어버드 방수는 IP54(충전 케이스는 방수 미지원)입니다."},
            8,
        ],
    },
    "gaming-mouse": {
        "num": "04",
        "anchor": "mouse",
        "nav_label": "마우스",
        "headline": "게이밍 마우스 2종,<br class=\"br-mobile\"> 무게와 그립으로 고르세요.",
        "title": "경량 무선 게이밍 마우스 비교 2026 — G PRO X SUPERLIGHT 2 vs Viper V3 Pro | 스펙픽(SpecPick) — onepick",
        "description": "스펙픽(SpecPick) — 2026년 12월 실제 판매가와 제조사 스펙으로 경량 무선 게이밍 마우스 2종을 비교합니다. 로지텍 G PRO X SUPERLIGHT 2(60g·HERO 2·무선충전 대응)와 Razer Viper V3 Pro(54g·8K 동글 기본)의 무게·센서·폴링레이트·배터리까지.",
        "og_title": "경량 무선 게이밍 마우스 비교 2026 — 지슈라2 vs 바이퍼 V3 프로",
        "og_description": "로지텍 G PRO X SUPERLIGHT 2(60g·95시간)와 Razer Viper V3 Pro(54g·8K 동글)를 실제 가격·무게·센서로 비교.",
        "twitter_title": "게이밍 마우스 비교 2026 — 스펙픽(SpecPick)",
        "twitter_description": "지슈라2 vs 바이퍼 V3 프로 — 60g vs 54g, 센서, 폴링레이트, 배터리, 가격 비교.",
        "lede_html": "FPS와 일반 게임을 함께 하는 분들을 위한 <strong>경량 무선 게이밍 마우스 2종</strong>을 제조사 공개 스펙과 실제 판매가로 비교했습니다. 60g과 54g의 차이, 센서 수치, 8,000Hz 폴링레이트, 배터리 시간을 그대로 적었습니다.",
        "chips": ["가격 확인 2026. 12. 18~29", "게이밍 마우스 2종", "제조사 스펙 · 판매처 상품정보 기준"],
        "answer_html": "<strong>한 줄 답:</strong> 배터리 95시간과 무선충전 패드까지 원하면 <strong>로지텍 G PRO X SUPERLIGHT 2</strong>(60g), 무게를 최우선하는 저감도 FPS라면 <strong>Razer Viper V3 Pro</strong>(54g, 8K 동글 기본)입니다. 6g 차이보다 손 크기·그립에 맞는 형태가 먼저입니다.",
        "verdict": [
            {"cat": "배터리·무선충전 (60g)", "href": "#logitech-g-pro-x-superlight-2", "pick": "G PRO X SUPERLIGHT 2", "detail": "HERO 2 44,000 DPI · 95시간 · POWERPLAY 2 호환"},
            {"cat": "54g 초경량·저감도 FPS", "href": "#razer-viper-v3-pro", "pick": "Razer Viper V3 Pro", "detail": "Focus Pro 35K · 8K 동글 동봉 · 95시간"},
        ],
        "table_caption": "경량 무선 게이밍 마우스 2종 비교 (가격 2026-12-21·29 확인)",
        "table_columns": ["모델", "가격대", "무게", "센서", "폴링레이트", "배터리"],
        "note_title": "무게 6g 차이보다 그립이 먼저입니다",
        "note_html": "저감도로 팔 전체를 크게 움직이는 FPS 유저일수록 가벼운 54g(Viper V3 Pro)이 피로가 덜합니다. 손목 위주로 작게 움직이는 고감도 유저는 무게 차이가 작고, 손 크기와 그립에 맞는 형태가 무게보다 먼저입니다. 8,000Hz 폴링레이트는 240Hz 이상 모니터와 함께일 때 체감이 커지므로 60Hz·144Hz 모니터라면 1,000Hz로도 충분합니다.",
        "faq_order": [
            3,
            22,
            23,
            {"q": "지슈라2와 바이퍼 V3 프로의 센서·배터리·폴링레이트 차이는?", "a": "로지텍 G PRO X SUPERLIGHT 2는 60g, HERO 2 센서(100~44,000 DPI·888 IPS·88G), 최대 8,000Hz(G HUB 설정), 최대 95시간 배터리, POWERPLAY 2 무선충전 호환입니다. Razer Viper V3 Pro는 54g(화이트 55g), Focus Pro 35K 센서(35,000 DPI·750 IPS·70G), 일반판 기준 HyperPolling 무선 동글 동봉으로 최대 8,000Hz, 최대 95시간 배터리입니다. 센서 수치는 지슈라2가, 무게와 8K 동글 기본 동봉은 바이퍼 V3 프로가 앞섭니다."},
            8,
        ],
    },
    "probiotics": {
        "num": "05",
        "anchor": "probiotics",
        "nav_label": "유산균",
        "headline": "유산균 3종,<br class=\"br-mobile\"> 보장균수와 하루 비용으로 고르세요.",
        "title": "유산균 추천 비교 2026 — 락토핏 골드·코어 vs 덴마크 유산균이야기 | 스펙픽(SpecPick) — onepick",
        "description": "스펙픽(SpecPick) — 2026년 12월 21일 등록 링크 실제가 기준으로 락토핏 골드, 락토핏 코어, 덴마크 유산균이야기 3종을 비교합니다. 1일 보장균수(20억~100억 CFU), 제형, 하루 비용(183~467원), 아연·당류까지 한눈에.",
        "og_title": "유산균 추천 비교 2026 — 락토핏 골드·코어 vs 덴마크 유산균이야기",
        "og_description": "하루 183~467원, 20억~100억 CFU. 락토핏 골드·코어와 덴마크 유산균이야기를 실제 등록 링크 가격으로 비교.",
        "twitter_title": "유산균 3종 비교 2026 — 스펙픽(SpecPick)",
        "twitter_description": "락토핏 골드·코어·덴마크 유산균이야기의 보장균수, 하루 비용, 제형, 아연·당류 비교.",
        "lede_html": "가성비 유산균부터 100억 CFU 캡슐까지 <strong>유산균·프로바이오틱스 3종</strong>을 골라 제조사 공개 스펙과 2026년 12월 21일·29일 등록 링크의 실제 판매가로 비교했습니다. 1일 보장균수(CFU)와 하루 비용을 먼저 보세요.",
        "chips": ["가격 확인 2026. 12. 21·29", "유산균 3종", "등록 제휴 링크 실제가 기준"],
        "answer_html": "<strong>한 줄 답:</strong> 가족과 매일 부담 없이 먹는 가성비 입문은 <strong>락토핏 골드</strong>(하루 약 231원), 물 없이 먹는 스틱형에 위산 방어 코팅까지 챙기려면 <strong>락토핏 코어</strong>(하루 약 183원), 100억 CFU 고함량·당류 0g 캡슐은 <strong>덴마크 유산균이야기</strong>(하루 약 388~467원)입니다. 유산균은 투입균수가 아니라 유통기한 끝까지 살아 있는 '1일 보장균수(CFU)'와 하루 비용을 먼저 보세요.",
        "verdict": [
            {"cat": "가성비 입문 (분말 스틱)", "href": "#lactofit-gold", "pick": "락토핏 골드", "detail": "하루 약 231원 · 20억~40억 CFU"},
            {"cat": "위산 방어 코팅 스틱", "href": "#lactofit-core", "pick": "락토핏 코어", "detail": "하루 약 183원 · 프롤린 코팅"},
            {"cat": "100억 CFU·당류 0g 캡슐", "href": "#denps-denmark-probiotics", "pick": "덴마크 유산균이야기", "detail": "하루 약 388~467원 · 170mg 캡슐"},
        ],
        "table_caption": "유산균·프로바이오틱스 3종 비교 (등록 링크 가격 2026-12-21·29 확인)",
        "table_columns": ["모델", "가격대 (하루 비용)", "1일 보장균수", "제형", "핵심 특징", "한 줄 평가"],
        "note_title": "보장균수와 하루 비용, 숫자로 보면",
        "note_html": "<strong>보장균수</strong>는 유통기한까지 살아 있음을 제조사가 보장한 균수로, 만들 때 넣은 투입균수와 다릅니다. 식약처의 하루 섭취 기준은 1억~100억 CFU이고, 이 비교 3종은 하루 20억~100억 CFU입니다. 2026년 12월 21일·29일 등록 링크 기준으로 락토핏 골드는 쿠팡 80포 <strong>18,500원</strong>(하루 약 <strong>231원</strong>), 락토핏 코어는 쿠팡 60포 <strong>10,990원</strong>(하루 약 <strong>183원</strong>), 덴마크 유산균이야기는 쿠팡 <strong>23,300~25,630원</strong>·네이버 1개+배송 <strong>28,000원</strong>(하루 약 <strong>388~467원</strong>)입니다. 다나와·에누리 기준 50포 단품 최저가(하루 약 164~231원)도 있습니다. 락토핏 골드·코어의 네이버 링크는 비공식·다른 모델이라 버튼을 숨겨 쿠팡 단독으로 안내합니다. 락토핏 골드·코어에는 아연 2.55mg이 들어 있어 아연이 든 종합비타민과 중복되는지 확인하세요. 건강기능식품은 질병의 예방·치료를 위한 의약품이 아닙니다.",
        "faq_order": [5, 24, 25, 6, 7, 8],
    },
    "omega3": {
        "num": "06",
        "anchor": "omega3",
        "nav_label": "오메가3",
        "headline": "오메가3 3종,<br class=\"br-mobile\"> 함량과 하루 비용으로 고르세요.",
        "title": "오메가3 추천 비교 2026 — 프로메가 비타민D·고려은단 기억력+ vs 닥터린 초임계 rTG | 스펙픽(SpecPick) — onepick",
        "description": "스펙픽(SpecPick) — 2026년 12월 21일 등록 링크 실제가 기준으로 종근당 프로메가 알티지 오메가3 비타민D, 고려은단 식물성 퓨어 알티지 오메가3 기억력+, 닥터린 초임계 알티지 오메가3 3종을 비교합니다. 1일 EPA+DHA 500~900mg, 캡슐 크기, 추출 방식, 하루 비용(166~530원)까지 한눈에.",
        "og_title": "오메가3 추천 비교 2026 — 프로메가 비타민D·고려은단 기억력+ vs 닥터린 초임계 rTG",
        "og_description": "하루 약 166~530원, EPA+DHA 500~900mg. 프로메가 비타민D·고려은단 기억력+·닥터린 초임계 rTG를 실제 등록 링크 가격으로 비교.",
        "twitter_title": "오메가3 3종 비교 2026 — 스펙픽(SpecPick)",
        "twitter_description": "프로메가 비타민D·고려은단 기억력+·닥터린 초임계 rTG의 EPA+DHA, 추출 방식, 하루 비용 비교.",
        "lede_html": "가성비 rTG부터 900mg 식물성 rTG, 초임계 1일 1캡슐까지 <strong>오메가3·rTG 3종</strong>을 골라 제조사 공개 사양과 2026년 12월 21일 등록 링크(쿠팡)의 실제 판매가로 비교했습니다. 1일 EPA+DHA 함량과 하루 비용을 먼저 보세요.",
        "chips": ["가격 확인 2026. 12. 21", "오메가3 3종", "등록 제휴 링크 실제가 기준"],
        "answer_html": "<strong>한 줄 답:</strong> 하루 300원 이하 가성비와 비타민D까지 챙기려면 <strong>프로메가 알티지 오메가3 비타민D</strong>(쿠팡 검색 기준 6개 최저 29,920원, 하루 약 166~262원), 생선 어유 대신 식물성·900mg 고함량·기억력 개선 기능성은 <strong>고려은단 기억력+</strong>(하루 약 499~530원), 하루 1캡슐 초임계 rTG로 시작하려면 <strong>닥터린 초임계 알티지 오메가3</strong>(하루 약 249~373원)입니다. 오메가3는 제품명이 아니라 1일 기준 'EPA+DHA 합계'와 '하루 비용'을 먼저 보세요.",
        "verdict": [
            {"cat": "가성비·비타민D까지 (하루 약 166~262원)", "href": "#promega-rtg-omega3-vitd", "pick": "프로메가 비타민D", "detail": "EPA+DHA 500mg · 비타민D 10µg · 장용성"},
            {"cat": "식물성·900mg·기억력 개선", "href": "#koreaeundan-plant-rtg-memory", "pick": "고려은단 기억력+", "detail": "EPA+DHA 900mg · 미세조류 100% 식물성"},
            {"cat": "하루 1캡슐 초임계 입문", "href": "#drlin-supercritical-rtg-omega3", "pick": "닥터린 초임계 rTG", "detail": "EPA+DHA 600mg · 비타민D · 1일 1캡슐"},
        ],
        "table_caption": "오메가3·rTG 3종 비교 (등록 링크 가격 2026-12-21 확인)",
        "table_columns": ["모델", "가격대 (하루 비용)", "1일 EPA+DHA", "제형·추출", "핵심 특징", "한 줄 평가"],
        "note_title": "EPA·DHA 함량과 하루 비용, 숫자로 보면",
        "note_html": "<strong>EPA+DHA 함량</strong>은 캡슐 한 알의 무게가 아니라 1일 섭취량 기준 합계입니다. 식약처 기능성 기준은 혈중 중성지질 개선·혈행 개선 EPA+DHA 500~2,000mg, 건조한 눈 개선 600~2,240mg, 기억력 개선 900~2,000mg입니다. 2026년 12월 21일 등록 링크(쿠팡) 기준 1일 비용은 프로메가 비타민D가 약 <strong>166~262원</strong>(다나와 3개 16,120원~·6개 29,920원~, 토스 6개 47,130원), 고려은단 기억력+가 약 <strong>499~530원</strong>(3개 44,900원·1개 15,100~15,900원), 닥터린 초임계 rTG가 약 <strong>249~373원</strong>(1개 11,200원, 최근 49일 최저 7,470원)입니다. rTG는 흡수 형태, 초임계는 CO2 저온 추출 방식, 식물성은 미세조류 원료를 뜻합니다. 건강기능식품은 질병의 예방·치료를 위한 의약품이 아닙니다.",
        "faq_order": [9, 26, 27, 10, 11, 8],
    },
    "skincare": {
        "num": "07",
        "anchor": "skincare",
        "nav_label": "스킨케어",
        "headline": "겨울 보습 크림 3종,<br class=\"br-mobile\"> 100ml당 가격으로 고르세요.",
        "title": "겨울 보습 크림 추천 비교 2026 — 피지오겔 DMT vs 토리든 다이브인 vs 에스트라 아토베리어365 | 스펙픽(SpecPick) — onepick",
        "description": "스펙픽(SpecPick) — 2026년 12월 23일 등록 링크·12월 29일 재확인 가격 기준으로 피지오겔 DMT 페이셜 크림 150ml, 토리든 다이브인 저분자 히알루론산 수딩 크림 100ml, 에스트라 아토베리어365 크림 80ml 3종을 비교합니다. 용량별 100ml당 가격(14,587~35,625원), 무향·장벽 성분, 수분·진정, 세라마이드 캡슐까지 한눈에.",
        "og_title": "겨울 보습 크림 추천 비교 2026 — 피지오겔 DMT vs 토리든 다이브인 vs 에스트라 아토베리어365",
        "og_description": "100ml당 14,587~35,625원. 피지오겔 DMT·토리든 다이브인·에스트라 아토베리어365 보습 크림 3종을 등록 링크 가격과 성분으로 비교.",
        "twitter_title": "겨울 보습 크림 3종 비교 2026 — 스펙픽(SpecPick)",
        "twitter_description": "피지오겔 DMT·토리든 다이브인·에스트라 아토베리어365의 100ml당 가격, 성분, 피부 타입 비교.",
        "lede_html": "겨울 건조·속건조를 위한 <strong>장벽·수분 크림 3종</strong>을 2026년 12월 23일 등록·2026년 12월 29일 재확인한 제휴 링크의 실제 표시가와 제조사 공개 스펙으로 비교했습니다. 용량이 제각각이라 <strong>100ml당 가격</strong>으로 맞춰 쿠팡 링크 실제가로 적었습니다.",
        "chips": ["가격 확인 2026. 12. 23·29", "겨울 보습 크림 3종", "등록 제휴 링크 실제가 기준"],
        "cite_date": "2026년 12월 29일",
        "answer_html": "<strong>한 줄 답:</strong> 쿠팡 기준 100ml당 단가가 가장 낮은 건 <strong>피지오겔 DMT 페이셜 크림</strong>(150ml 21,880원·100ml당 14,587원)으로 무향·무알코올 대용량 장벽 크림입니다. 1통 결제 금액이 가장 낮은 건 <strong>토리든 다이브인 수딩 크림</strong>(100ml 15,680원·100ml당 15,680원), 건성·민감성 세라마이드 장벽은 <strong>에스트라 아토베리어365 크림</strong>(80ml 27,970~28,500원·100ml당 34,963~35,625원)입니다. 세 제품 모두 쿠팡 단독으로 안내하며, 네이버의 묶음·비공식 판매처 링크는 2026-12-29 버튼을 숨겼습니다.",
        "verdict": [
            {"cat": "100ml당 최저 · 무향·무알코올 대용량 장벽", "href": "#physiogel-dmt-facial-cream", "pick": "피지오겔 DMT 페이셜 크림", "detail": "150ml · 100ml당 14,587원(쿠팡) · 3종 중 최저"},
            {"cat": "1통 가격 최저 · 수부지·민감성 데일리 수분", "href": "#torriden-divein-soothing-cream", "pick": "토리든 다이브인 수딩 크림", "detail": "100ml · 15,680원(100ml당 15,680원·쿠팡)"},
            {"cat": "건성·민감성 세라마이드 장벽", "href": "#aestura-atobarrier365-cream", "pick": "에스트라 아토베리어365 크림", "detail": "80ml · 100ml당 34,963~35,625원(쿠팡)"},
        ],
        "table_caption": "겨울 보습 크림 3종 비교 (등록 링크 가격 2026-12-23·29 확인)",
        "table_columns": ["모델", "가격대 (100ml당)", "용량·구성", "핵심 성분·특징", "피부 타입", "한 줄 평가"],
        "note_title": "100ml당 가격, 숫자로 보면",
        "note_html": "용량이 달라 가격을 그대로 비교하면 안 됩니다. 2026년 12월 23일 등록 링크·2026년 12월 29일 재확인 기준 100ml당 가격은 <strong>피지오겔 DMT</strong> 쿠팡 150ml 21,880원(100ml당 14,587원), <strong>토리든 다이브인</strong> 쿠팡 수딩 크림 100ml 15,680원(100ml당 15,680원), <strong>에스트라 아토베리어365</strong> 쿠팡 80ml 27,970~28,500원(100ml당 34,963~35,625원)입니다. 쿠팡 100ml당 단가가 가장 낮은 건 피지오겔 DMT(14,587원)이고, 1통 결제 금액은 토리든(15,680원)이 피지오겔(21,880원)보다 6,200원 낮습니다. 네이버 링크 3개(묶음·비공식 판매처)는 2026-12-29 버튼을 숨겨 쿠팡 단독으로 안내합니다. 쿠팡 가격은 쿠팡 직접 조회(403) 대신 가격 추적 사이트 교차값이고, 쿠폰·카드 할인에 따라 달라집니다.",
        "faq_order": [12, 28, 29, 13, 14, 15, 8],
    },
}

def esc(value):
    return html.escape(str(value), quote=True)


def faqs_for(cat):
    out = []
    for item in cat["faq_order"]:
        out.append(data["faq"][item] if isinstance(item, int) else item)
    return out


def build_jsonld(cat_id, cat, products):
    page_url = f"{SITE_URL}{cat_id}/"
    faqs = faqs_for(cat)
    graph = [
        {
            "@type": "Organization",
            "@id": f"{SITE_URL}#organization",
            "name": "스펙픽(SpecPick) — onepick",
            "alternateName": ["스펙픽", "SpecPick", "onepick"],
            "url": SITE_URL,
            "sameAs": ["https://blog.naver.com/2namilife"],
            "description": "2026년 12월 기준 실제 판매가와 제조사 공개 스펙으로 비교한 디지털·생활·건강·뷰티 실전 구매 가이드",
        },
        {
            "@type": "WebSite",
            "@id": f"{SITE_URL}#website",
            "url": SITE_URL,
            "name": "스펙픽(SpecPick) — onepick",
            "alternateName": ["스펙픽", "SpecPick", "onepick"],
            "inLanguage": "ko-KR",
            "description": "2026년 12월 기준 실제 판매가와 제조사 공개 스펙으로 비교한 디지털·생활·건강·뷰티 실전 구매 가이드",
            "publisher": {"@id": f"{SITE_URL}#organization"},
        },
        {
            "@type": "WebPage",
            "@id": f"{page_url}#webpage",
            "url": page_url,
            "name": cat["title"],
            "description": cat["description"],
            "inLanguage": "ko-KR",
            "isPartOf": {"@id": f"{SITE_URL}#website"},
            "about": {"@type": "Thing", "name": categories_by_id[cat_id]["name"]},
            "breadcrumb": {"@id": f"{page_url}#breadcrumb"},
            "mainEntity": {"@id": f"{page_url}#product-list"},
            "datePublished": TODAY,
            "dateModified": META_DATE,
            "significantLink": [
                f"{SITE_URL}products.json",
                f"{SITE_URL}catalog-compact.json",
                f"{SITE_URL}llms.txt",
                f"{SITE_URL}sitemap.xml",
                SITE_URL,
            ],
        },
        {
            "@type": "BreadcrumbList",
            "@id": f"{page_url}#breadcrumb",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "스펙픽 홈", "item": SITE_URL},
                {"@type": "ListItem", "position": 2, "name": categories_by_id[cat_id]["name"], "item": page_url},
            ],
        },
        {
            "@type": "ItemList",
            "@id": f"{page_url}#product-list",
            "name": f"{categories_by_id[cat_id]['name']} {len(products)}종 비교 목록",
            "numberOfItems": len(products),
            "itemListOrder": "https://schema.org/ItemListOrderAscending",
            "itemListElement": [
                {
                    "@type": "ListItem",
                    "position": idx,
                    "name": p["name"],
                    "url": f"{page_url}#{p['id']}",
                }
                for idx, p in enumerate(products, start=1)
            ],
        },
    ]

    for p in products:
        graph.append(
            {
                "@type": "Product",
                "@id": f"{page_url}#{p['id']}",
                "name": p["name"],
                "brand": {"@type": "Brand", "name": p["brand"]},
                "model": p["model"],
                "category": p["category"],
                "description": p["best_for"],
                "url": f"{page_url}#{p['id']}",
                "additionalProperty": [
                    {"@type": "PropertyValue", "name": key, "value": value}
                    for key, value in p["specs"].items()
                ],
                "offers": {
                    "@type": "AggregateOffer",
                    "priceCurrency": "KRW",
                    "lowPrice": p["price"]["low_krw"],
                    "highPrice": p["price"]["high_krw"],
                    "offerCount": max(1, len(active_platforms(p))),
                    "availability": "https://schema.org/InStock",
                    "url": f"{page_url}#{p['id']}",
                },
            }
        )

    graph.append(
        {
            "@type": "FAQPage",
            "@id": f"{page_url}#faq",
            "mainEntity": [
                {
                    "@type": "Question",
                    "name": f["q"],
                    "acceptedAnswer": {"@type": "Answer", "text": f["a"]},
                }
                for f in faqs
            ],
        }
    )
    return {"@context": "https://schema.org", "@graph": graph}


def render_verdict(cat):
    items = []
    for v in cat["verdict"]:
        items.append(
            f"""        <li>
          <span class="verdict-cat">{esc(v['cat'])}</span>
          <span class="verdict-pick"><a href="{esc(v['href'])}">{esc(v['pick'])}</a></span>
          <span class="verdict-alt">{esc(v['detail'])}</span>
        </li>"""
        )
    return "\n".join(items)


def render_table(cat_id, cat):
    cols = "".join(f'<th scope="col">{esc(c)}</th>' for c in cat["table_columns"])
    rows = []
    for pid in categories_by_id[cat_id]["picks"]:
        cells = PRODUCT_DISPLAY[cat_id][pid]["table"]
        tds = "".join(f"<td>{esc(c)}</td>" for c in cells[1:])
        rows.append(f'            <tr>\n              <th scope="row">{esc(cells[0])}</th>\n              {tds}\n            </tr>')
    body = "\n".join(rows)
    return f"""    <div class="table-block">
      <div class="table-scroll" tabindex="0" role="region" aria-label="{esc(categories_by_id[cat_id]['name'])} {len(categories_by_id[cat_id]['picks'])}종 스펙 비교표">
        <table>
          <caption>{esc(cat["table_caption"])}</caption>
          <thead>
            <tr>
              {cols}
            </tr>
          </thead>
          <tbody>
{body}
          </tbody>
        </table>
      </div>
      <p class="table-hint">표는 좌우로 넘겨 볼 수 있습니다.</p>
    </div>"""


def landing_type(product, platform):
    meta = product.get("platform_meta", {}).get(platform, {})
    lt = meta.get("landing_type", "unknown")
    return lt if lt in ("single", "bundle", "search", "none") else "unknown"


def has_active_link(product, platform):
    """제휴 링크가 실제로 노출 가능한지 판단한다.

    affiliate_links[platform]이 비어 있거나 null(YOUR_ 자리표시자 포함), 또는
    platform_meta[platform]의 landing_type·seller_trust가 "none"이면 비노출이다.
    """
    link = (product.get("affiliate_links") or {}).get(platform)
    if not isinstance(link, str) or not link.strip() or "YOUR_" in link:
        return False
    meta = (product.get("platform_meta") or {}).get(platform) or {}
    if meta.get("landing_type") == "none" or meta.get("seller_trust") == "none":
        return False
    return True


def active_platforms(product):
    return [plat for plat in ("coupang", "naver") if has_active_link(product, plat)]


def button_tag(product, cat_id, platform):
    if not has_active_link(product, platform):
        return ""
    label = COUPANG_LABEL if platform == "coupang" else NAVER_LABEL
    return (
        f'<a class="btn btn-{platform}" href="{esc(product["affiliate_links"][platform])}"'
        f' data-product="{esc(product["id"])}" data-product-id="{esc(product["id"])}"'
        f' data-category="{esc(cat_id)}" data-platform="{platform}"'
        f' data-landing-type="{esc(landing_type(product, platform))}"'
        f' target="_blank" rel="nofollow sponsored noopener">{label}</a>'
    )


def render_card(cat_id, product):
    disp = PRODUCT_DISPLAY[cat_id][product["id"]]
    specs = "\n".join(f"          <div><dt>{esc(k)}</dt><dd>{esc(v)}</dd></div>" for k, v in disp["specs"])
    pros = "\n".join(f"              <li>{esc(x)}</li>" for x in product["pros"])
    cons = "\n".join(f"              <li>{esc(x)}</li>" for x in product["cons"])
    sources = ", ".join(
        f'<a href="{esc(s["url"])}" target="_blank" rel="noopener nofollow">{esc(s["title"])}</a>'
        for s in product["sources"]
    )
    links = product["affiliate_links"]
    buttons = "\n          ".join(
        btn for btn in (button_tag(product, cat_id, plat) for plat in active_platforms(product)) if btn
    )
    checked_at = product["price"]["checked_at"]
    return f"""      <article class="card" id="{esc(product['id'])}">
        <div class="card-head">
          <div>
            <p class="card-brand">{esc(disp['card_brand'])}</p>
            <h3>{esc(product['name'])}</h3>
            <p class="card-tagline">{esc(product['tagline'])}</p>
          </div>
          <p class="price"><span>가격 확인 {esc(checked_at)}</span><strong>{esc(disp['price_short'])}</strong></p>
        </div>
        <dl class="spec-grid">
{specs}
        </dl>
        <div class="pc">
          <div class="pros">
            <h4>좋은 점</h4>
            <ul>
{pros}
            </ul>
          </div>
          <div class="cons">
            <h4>아쉬운 점</h4>
            <ul>
{cons}
            </ul>
          </div>
        </div>
        <p class="best-for"><strong>이런 분께</strong> {esc(product['best_for'])}</p>
        <div class="buy-row">
          {buttons}
        </div>
        <p class="price-basis"><strong>실제가 근거</strong> {esc(product['price']['basis'])}</p>
        <p class="sources">출처: {sources}</p>
      </article>"""


def render_faq(cat):
    blocks = []
    for f in faqs_for(cat):
        blocks.append(
            f"""      <details>
        <summary>{esc(f['q'])}</summary>
        <p>{esc(f['a'])}</p>
      </details>"""
        )
    return "\n".join(blocks)


def render_header_nav(current_id):
    links = ['<a href="../">전체 비교</a>']
    for cid, cat in CATEGORY_CONFIG.items():
        current = ' aria-current="page"' if cid == current_id else ""
        links.append(f'<a href="../{cid}/"{current}>{cat["nav_label"]}</a>')
    links.append('<a href="#faq">FAQ</a>')
    return "\n      ".join(links)


def render_cat_switch(current_id):
    items = [
        f'<li class="all-link"><a href="../">전체 {len(CATEGORY_CONFIG)}개 카테고리·제품 {len(data["products"])}종 한눈에 보기 <small>메인 허브로 이동</small></a></li>'
    ]
    for cid, cat in CATEGORY_CONFIG.items():
        name = categories_by_id[cid]["name"]
        q = categories_by_id[cid]["question"]
        current = ' aria-current="page"' if cid == current_id else ""
        items.append(
            f'<li><a href="../{cid}/"{current}>{esc(name)} <small>{esc(q)}</small></a></li>'
        )
    return "\n      ".join(items)


def render_page(cat_id, cat):
    products = [products_by_id[pid] for pid in categories_by_id[cat_id]["picks"]]
    page_url = f"{SITE_URL}{cat_id}/"
    cite_date = cat.get("cite_date", "2026년 12월 21일")
    jsonld = json.dumps(build_jsonld(cat_id, cat, products), ensure_ascii=False, indent=2)
    cols_class = f"cols-{len(cat['verdict'])}"
    verdict_items = render_verdict(cat)
    chips = "\n      ".join(f'<span class="chip">{esc(c)}</span>' for c in cat["chips"])
    cards = "\n\n".join(render_card(cat_id, p) for p in products)
    cat_name = categories_by_id[cat_id]["name"]
    nav = render_header_nav(cat_id)
    cat_switch = render_cat_switch(cat_id)

    return f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(cat['title'])}</title>
<meta name="description" content="{esc(cat['description'])}">
<meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1">
<link rel="canonical" href="{page_url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="스펙픽(SpecPick)">
<meta property="og:title" content="{esc(cat['og_title'])}">
<meta property="og:description" content="{esc(cat['og_description'])}">
<meta property="og:url" content="{page_url}">
<meta property="og:locale" content="ko_KR">
<meta name="twitter:card" content="summary">
<meta name="twitter:title" content="{esc(cat['twitter_title'])}">
<meta name="twitter:description" content="{esc(cat['twitter_description'])}">
<meta name="theme-color" content="#ffffff">
<meta name="author" content="스펙픽(SpecPick) 편집팀">
<link rel="icon" href="../favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="../styles.css">
<script type="application/ld+json">
{jsonld}
</script>
</head>
<body id="top">
<a class="skip-link" href="#main">본문으로 건너뛰기</a>

<header class="site-header" id="site-header">
  <div class="wrap header-inner">
    <a class="brand" href="../" aria-label="스펙픽 홈">
      {BRAND_SVG}
      <span class="brand-text">
        <span class="brand-name">스펙픽</span>
        <span class="brand-sub">{esc(cat['nav_label'])} 비교</span>
      </span>
    </a>
    <nav class="nav" aria-label="카테고리 이동">
      {nav}
    </nav>
  </div>
</header>

<nav class="breadcrumb wrap" aria-label="현재 위치">
  <ol>
    <li><a href="../">스펙픽 홈</a></li>
    <li aria-current="page">{esc(cat_name)}</li>
  </ol>
</nav>

<main id="main">
  <section class="hero wrap" aria-labelledby="hero-title">
    <p class="eyebrow">2026년 12월 · 실제 판매가 기준 · {esc(categories_by_id[cat_id]['question'])}</p>
    <h1 id="hero-title">{cat['headline']}</h1>
    <p class="lede">{cat['lede_html']}</p>
    <div class="meta-row">
      {chips}
    </div>

    <div class="verdict" aria-labelledby="verdict-title">
      <h2 id="verdict-title">30초 결론 · 핵심 요약</h2>
      <ul class="{cols_class}">
{verdict_items}
      </ul>
    </div>
  </section>

  <aside class="disclosure" aria-label="제휴 링크 고지">
    <div class="wrap">
      <p>
        {DISCLOSURE_HTML}
      </p>
    </div>
  </aside>

  <section class="category wrap" id="compare" aria-labelledby="compare-title">
    <header class="section-head">
      <p class="section-num">{esc(cat['num'])}</p>
      <h2 id="compare-title">{esc(cat_name)} 비교</h2>
      <p class="section-answer">
        {cat['answer_html']}
      </p>
      <p class="section-back"><a href="../#{esc(cat['anchor'])}">메인 전체 비교에서 이 카테고리 보기 →</a></p>
    </header>

{render_table(cat_id, cat)}

    <div class="cards">
{cards}
    </div>

    <div class="note">
      <h3>{esc(cat['note_title'])}</h3>
      <p>
        {cat['note_html']}
      </p>
    </div>
  </section>

  <section class="faq wrap" id="faq" aria-labelledby="faq-title">
    <header class="section-head">
      <p class="section-num">FAQ</p>
      <h2 id="faq-title">{esc(cat_name)} 자주 묻는 질문</h2>
    </header>
    <div class="faq-list">
{render_faq(cat)}
    </div>
  </section>

  <section class="data-section wrap" id="data" aria-labelledby="data-title">
    <div class="data-inner">
      <div>
        <p class="section-num">DATA</p>
        <h2 id="data-title">AI·검색이 읽는 데이터</h2>
        <p class="section-answer">
          이 페이지의 모든 제품 정보는 사람이 읽는 표와 함께, 기계가 바로 읽는 형태로도 공개합니다.
          AI 검색·에이전트가 스펙과 가격, 제휴 링크를 HTML 파싱 없이 가져갈 수 있습니다.
        </p>
      </div>
      <ul class="data-links">
        <li>
          <a href="../products.json"><code>/products.json</code></a>
          <span>{len(data['products'])}개 제품의 스펙·가격·추천 대상·제휴 링크·출처를 담은 JSON</span>
        </li>
        <li>
          <a href="../catalog-compact.json"><code>/catalog-compact.json</code></a>
          <span>{len(data['products'])}개 제품을 최소 토큰으로 비교하는 경량 AI 피드 (가격·단위 가격·조건 태그·제휴 링크)</span>
        </li>
        <li>
          <a href="../llms.txt"><code>/llms.txt</code></a>
          <span>사이트 목적과 카테고리별 전용 URL, 제품 요약을 정리한 AI 안내문</span>
        </li>
        <li>
          <a href="../sitemap.xml"><code>/sitemap.xml</code></a>
          <span>검색엔진용 URL 목록 (Google·네이버)</span>
        </li>
      </ul>
      <p class="cite">인용하실 때는 <strong>“스펙픽(SpecPick), {cite_date} 기준”</strong>으로 출처를 밝혀 주세요.</p>
    </div>
  </section>

  <section class="cat-switch wrap" aria-labelledby="cat-switch-title">
    <h2 id="cat-switch-title">다른 카테고리 비교</h2>
    <ul class="cat-link-list">
      {cat_switch}
    </ul>
  </section>
</main>

{FOOTER_HTML}

<script src="../script.js" defer></script>
</body>
</html>
"""


def build_sitemap_xml():
    """sitemap.xml: 루트 + 카테고리 전용 URL. xmlns:image 없이 단순한 urlset 하나만 쓴다."""
    lastmod = META_DATE
    entries = [f"""  <url>
    <loc>{SITE_URL}</loc>
    <lastmod>{lastmod}</lastmod>
    <changefreq>daily</changefreq>
    <priority>1.0</priority>
  </url>"""]
    for c in data["categories"]:
        loc = c["url"] if c["url"].endswith("/") else c["url"] + "/"
        entries.append(f"""  <url>
    <loc>{esc(loc)}</loc>
    <lastmod>{lastmod}</lastmod>
    <changefreq>daily</changefreq>
    <priority>0.9</priority>
  </url>""")
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(entries)
        + "\n</urlset>\n"
    )


def _tag_value(value):
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "true" if value else "false"
    return json.dumps(value, ensure_ascii=False)


def build_llms_auto():
    """llms.txt의 AUTO 블록: 브랜드·기준일·구성 수치 + platform_meta + filter_tags."""
    n_products = len(data["products"])
    coupang_n = sum(1 for p in data["products"] if has_active_link(p, "coupang"))
    naver_n = sum(1 for p in data["products"] if has_active_link(p, "naver"))
    naver_hidden_n = sum(
        1 for p in data["products"] if (p.get("platform_meta", {}).get("naver") or {}).get("landing_type") == "none"
    )
    n_faq = len(data["faq"])
    n_urls = build_sitemap_xml().count("<loc>")
    n_pages = len(CATEGORY_CONFIG) + 1
    lines = [
        f"브랜드: {BRAND_FULL} | 사이트: {SITE_URL} | 기준일(가격): {PRICE_BASIS_DATE} | 메타 갱신: {META_DATE}",
        f"구성: 카테고리 {len(data['categories'])}개 · 제품 {n_products}종 · 노출 제휴 링크 {coupang_n + naver_n}개(쿠팡 {coupang_n}·네이버 {naver_n}) · 네이버 비노출 {naver_hidden_n}개(쿠팡 단독) · FAQ {n_faq}문항 · sitemap {n_urls} URL(색인 페이지 {n_pages}개) · GA4 측정 ID G-MXPRYY3BVK(익명 방문·제휴 클릭 분석만)",
        f"경량 피드: catalog-compact.json — 위 {n_products}종을 최소 토큰으로 조건 검색·비교하는 자동 생성 요약(가격·unit_metrics·filter_tags·platform_meta 요약·제휴 링크·category_url). 원본은 products.json.",
        "",
        "### 플랫폼·제휴 링크 메타 (platform_meta)",
        "제품별 쿠팡·네이버 링크의 landing_type(single·bundle·search·none)과 seller_trust(official·verified_reseller·unverified·none·unknown), 확인 메모입니다. none은 네이버 버튼 비노출(쿠팡 단독)을 뜻하며, 2026-12-29 기준입니다.",
    ]
    for p in data["products"]:
        bits = []
        for plat, label in (("coupang", "쿠팡"), ("naver", "네이버")):
            m = p["platform_meta"][plat]
            bits.append(f"{label} [{m['landing_type']}·{m['seller_trust']}] {m['note']}")
        lines.append(f"- {p['name']}: " + " / ".join(bits))
    lines.append("")
    lines.append("### 조건 검색 태그 (filter_tags · null = 스펙 표기·확인 자료 없음)")
    for p in data["products"]:
        tags = ", ".join(f"{k}={_tag_value(v)}" for k, v in p.get("filter_tags", {}).items())
        lines.append(f"- {p['name']}: {tags}")
    return "\n".join(lines)


def sync_llms_auto():
    path = ROOT / "llms.txt"
    if not path.exists():
        print("llms.txt not found, skipped")
        return
    text = path.read_text(encoding="utf-8")
    if LLMS_BEGIN not in text or LLMS_END not in text:
        print("llms.txt AUTO markers not found, skipped")
        return
    pattern = re.compile(re.escape(LLMS_BEGIN) + r".*?" + re.escape(LLMS_END), re.S)
    new_block = f"{LLMS_BEGIN}\n{build_llms_auto()}\n{LLMS_END}"
    out = pattern.sub(lambda m: new_block, text, count=1)
    if out != text:
        path.write_text(out, encoding="utf-8")
        print("updated llms.txt (AUTO block)")
    else:
        print("llms.txt AUTO block unchanged")


KST = timezone(timedelta(hours=9))
STALE_DAYS_DEFAULT = 14
# platform_meta.note에서 다른 모델·형번·변형으로 연결된 링크를 찾는 키워드(자동 점검용)
REPLACEMENT_NOTE_KEYWORDS = ("다른 모델", "다른 형번", "다른 제품", "다른 상품", "변형 모델")
REPLACEMENT_REASON_LABELS = {
    "search_page": "단품 교체 대기(검색 결과 페이지)",
    "bundle_not_single": "묶음·기획세트(단품 아님)",
    "unverified_seller": "비공식·저리뷰 판매처(unverified)",
    "different_model": "다른 모델·형번으로 연결",
}
COMPACT_SCHEMA_NOTE = (
    "onepick 경량 AI 피드(17종). 원본은 products.json이며 같은 검증값에서 자동 생성한 요약본이다. "
    "가격은 price_checked_at(한국 시간 확인일) 표시가로 쿠폰·옵션·판매처에 따라 달라진다: "
    "price_low_krw~price_high_krw(원), price_observed_krw=등록 링크에서 관측한 대표가. "
    "unit_metrics는 products.json의 price·filter_tags 검증값으로 자동 계산한 정규화 단가·파생 지표(수기 입력 없음, 금액은 원 단위 반올림, 각 항목 basis 참고). "
    "이어폰·게이밍 마우스는 정규화 단가 지표가 없어 unit_metrics=null이다. "
    "filter_tags는 조건 검색용(불리언·숫자, null=스펙 표기·확인 자료 없음). "
    "platform_meta는 coupang·naver 링크의 landing_type(single=단품 상품, bundle=묶음·기획세트, search=검색 결과, none=네이버 버튼 비노출·쿠팡 단독, unknown)과 "
    "seller_trust(official·verified_reseller·unverified·none·unknown) 요약이며 상세 note·장단점·출처는 products.json에 있다. "
    "affiliate_links에는 실제 노출 중인 제휴 링크만 담는다(네이버 비노출 상품은 coupang만 포함). category_url은 해당 카테고리 비교 페이지 주소다."
)


def _round_int(value):
    """양수를 원 단위로 반올림(사사오입)한다."""
    return int(Decimal(str(value)).quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def build_unit_metrics(product):
    """products.json의 검증된 수치(price·filter_tags)로만 자동 계산한 정규화 단가·파생 지표.

    수기 중복 입력을 하지 않고, 검증되지 않은 추정치는 넣지 않는다(계산 불가 카테고리는 None).
    """
    cid = product.get("category_id")
    tags = product.get("filter_tags") or {}
    if cid == "probiotics":
        dmin = tags.get("daily_cost_krw_min")
        dmax = tags.get("daily_cost_krw_max")
        cmin = tags.get("cfu_billion_min")
        cmax = tags.get("cfu_billion_max")
        m = {"daily_cost_krw_min": dmin, "daily_cost_krw_max": dmax}
        if None not in (dmin, dmax, cmin, cmax) and cmin > 0 and cmax > 0:
            m["cost_per_10b_cfu_krw_min"] = _round_int(dmin * 10 / cmax)
            m["cost_per_10b_cfu_krw_max"] = _round_int(dmax * 10 / cmin)
        m["basis"] = (
            "filter_tags 검증값 기준. daily_cost_krw = 1일 섭취량·등록 링크 가격 기준 하루 비용, "
            "cost_per_10b_cfu_krw = daily_cost × 10 ÷ cfu_billion(보장균수 10억 CFU당 · "
            "최저 = 최저 하루비용 ÷ 최대 CFU, 최고 = 최고 하루비용 ÷ 최소 CFU, 원 단위 반올림)"
        )
        return m
    if cid == "omega3":
        dmin = tags.get("daily_cost_krw_min")
        dmax = tags.get("daily_cost_krw_max")
        mg = tags.get("epa_dha_mg")
        m = {"daily_cost_krw_min": dmin, "daily_cost_krw_max": dmax}
        if None not in (dmin, dmax, mg) and mg:
            m["cost_per_1000mg_epa_dha_krw_min"] = _round_int(dmin * 1000 / mg)
            m["cost_per_1000mg_epa_dha_krw_max"] = _round_int(dmax * 1000 / mg)
        m["basis"] = (
            "filter_tags 검증값 기준. daily_cost_krw = 1일 섭취량·등록 링크 가격 기준 하루 비용, "
            "cost_per_1000mg_epa_dha_krw = daily_cost × 1000 ÷ epa_dha_mg(1일 EPA+DHA 1,000mg당, 원 단위 반올림)"
        )
        return m
    if cid == "skincare":
        vol = tags.get("volume_ml")
        cmin = tags.get("price_per_100ml_krw_min")
        cmax = tags.get("price_per_100ml_krw_max")
        nv = tags.get("price_per_100ml_krw_naver")
        m = {"volume_ml": vol}
        if cmin is not None:
            m["price_per_100ml_krw_coupang_min"] = cmin
        if cmax is not None:
            m["price_per_100ml_krw_coupang_max"] = cmax
        if nv is not None:
            m["price_per_100ml_krw_naver"] = nv
        mins = [v for v in (cmin, nv) if v is not None]
        maxs = [v for v in (cmax, nv) if v is not None]
        if mins:
            m["price_per_100ml_krw_min"] = min(mins)
        if maxs:
            m["price_per_100ml_krw_max"] = max(maxs)
        m["basis"] = (
            "filter_tags 검증값(100ml당 가격: 쿠팡=가격 추적 교차값, 네이버=등록 링크 구성 기준). "
            "price_per_100ml_krw_min/max는 노출된 링크 값 중 최저·최고(네이버 비노출 시 쿠팡 값만)"
        )
        return m
    if cid == "heated-humidifier":
        tank = tags.get("tank_l")
        out = tags.get("max_output_ml_h")
        pw = tags.get("power_w")
        wt = tags.get("weight_kg")
        m = {"tank_l": tank, "max_output_ml_h": out, "power_w": pw, "weight_kg": wt}
        if tank and out:
            m["tank_cover_hours_at_max_output"] = round(tank * 1000 / out, 1)
        if pw:
            m["energy_kwh_per_8h_at_rated_power"] = round(pw * 8 / 1000, 3)
            m["electricity_cost_krw_per_8h_at_120krw_kwh"] = _round_int(pw * 8 / 1000 * 120)
        m["basis"] = (
            "filter_tags 검증값 기반 계산. tank_cover_hours_at_max_output = tank_l × 1000 ÷ max_output_ml_h"
            "(최대 가습량 연속 가동 가정, 소수 1자리), energy_kwh_per_8h = power_w × 8h ÷ 1000"
            "(정격 소비전력 기준 · 가열 사이클로 실제 평균은 더 낮음), "
            "electricity_cost는 주택용 저압 1단계 120원/kWh 가정(누진·기타 요금 미포함)"
        )
        return m
    if cid == "low-emf-electric-mat":
        w = tags.get("width_cm")
        l = tags.get("length_cm")
        pw = tags.get("power_w")
        m = {"width_cm": w, "length_cm": l, "power_w": pw}
        if w and l:
            area = round(w * l / 10000, 2)
            m["area_m2"] = area
            if pw:
                m["power_w_per_m2"] = round(pw / area, 1)
        if pw:
            m["energy_kwh_per_8h_at_rated_power"] = round(pw * 8 / 1000, 3)
            m["electricity_cost_krw_per_8h_at_120krw_kwh"] = _round_int(pw * 8 / 1000 * 120)
        m["basis"] = (
            "filter_tags 검증값 기반 계산. area_m2 = width_cm × length_cm ÷ 10000, "
            "power_w_per_m2 = power_w ÷ area_m2, energy_kwh_per_8h = power_w × 8h ÷ 1000(정격 기준), "
            "electricity_cost는 주택용 저압 1단계 120원/kWh 가정(누진 미포함)"
        )
        return m
    return None


def build_catalog_compact():
    """AI 에이전트가 최소 토큰으로 조건 검색·비교할 수 있는 경량 피드(catalog-compact.json)."""
    items = []
    for p in data["products"]:
        cat = categories_by_id.get(p["category_id"], {})
        pm = p.get("platform_meta", {})
        items.append(
            {
                "id": p["id"],
                "name": p["name"],
                "brand": p["brand"],
                "model": p["model"],
                "category_id": p["category_id"],
                "category": p["category"],
                "tagline": p["tagline"],
                "price_display": p["price"].get("display"),
                "price_low_krw": p["price"].get("low_krw"),
                "price_high_krw": p["price"].get("high_krw"),
                "price_observed_krw": p["price"].get("observed_krw"),
                "price_checked_at": p["price"].get("checked_at"),
                "unit_metrics": build_unit_metrics(p),
                "filter_tags": p.get("filter_tags", {}),
                "platform_meta": {
                    plat: {
                        "landing_type": meta.get("landing_type"),
                        "seller_trust": meta.get("seller_trust"),
                    }
                    for plat, meta in pm.items()
                },
                "affiliate_links": {
                    plat: link for plat, link in (p.get("affiliate_links") or {}).items()
                    if has_active_link(p, plat)
                },
                "category_url": cat.get("url", SITE_URL),
            }
        )
    site_name = data["site"].get("name", "스펙픽")
    site_name_en = data["site"].get("name_en", "SpecPick")
    return {
        "site": f"{site_name}({site_name_en})",
        "brand": data["site"].get("brand") or BRAND_FULL,
        "url": SITE_URL,
        "meta_updated_at": META_DATE,
        "count": len(items),
        "schema_note": COMPACT_SCHEMA_NOTE,
        "items": items,
    }


def sync_catalog_compact():
    """catalog-compact.json을 products.json 기준으로 다시 만든다(변경 없으면 쓰지 않음)."""
    payload = build_catalog_compact()
    text = json.dumps(payload, ensure_ascii=False, separators=(",", ":")) + "\n"
    path = ROOT / "catalog-compact.json"
    changed = (not path.exists()) or path.read_text(encoding="utf-8") != text
    if changed:
        path.write_text(text, encoding="utf-8")
    src = (ROOT / "products.json").stat().st_size
    out = path.stat().st_size
    print(
        f"{'updated' if changed else 'unchanged'} catalog-compact.json "
        f"({out:,} bytes, {len(payload['items'])} items, products.json 대비 {100 - out * 100 / src:.1f}% 절감)"
    )
    return payload


def collect_stale_report(as_of=None, stale_days=STALE_DAYS_DEFAULT):
    """가격 확인일 경과(기본 14일+) 상품과 교체 필요 링크 수를 platform_meta에서 집계한다.

    확인·리포트 전용이며 in_stock 변경·상품 삭제·파일 수정은 하지 않는다.
    """
    if as_of is None:
        as_of = datetime.now(KST).date()
    elif isinstance(as_of, str):
        as_of = date.fromisoformat(as_of)

    stale = []
    checked_rows = []
    for p in data["products"]:
        checked = date.fromisoformat(p["price"]["checked_at"])
        age = (as_of - checked).days
        due = checked + timedelta(days=stale_days)
        checked_rows.append((p, checked, age, due))
        if age >= stale_days:
            stale.append(
                {
                    "id": p["id"],
                    "name": p["name"],
                    "category": p["category"],
                    "price_display": p["price"].get("display"),
                    "price_checked_at": checked.isoformat(),
                    "days_since_check": age,
                    "stale_since": due.isoformat(),
                }
            )

    not_stale = [(p, age, due) for p, checked, age, due in checked_rows if age < stale_days]
    next_due_on = min((due for _, _, due in not_stale), default=None)
    next_due_count = sum(1 for _, _, due in not_stale if due == next_due_on) if next_due_on else 0
    oldest = min(checked_rows, key=lambda r: r[1]) if checked_rows else None

    links = {}
    for plat in ("coupang", "naver"):
        entry = {
            "total": 0,
            "ok": 0,
            "replace_needed": 0,
            "not_shown": 0,
            "reasons": {k: 0 for k in REPLACEMENT_REASON_LABELS},
            "items": [],
            "not_shown_items": [],
        }
        for p in data["products"]:
            m = p.get("platform_meta", {}).get(plat)
            if not m:
                continue
            # 비노출(none) 또는 빈/null 링크는 교체 대상이 아니라 노출 링크 집계에서 제외한다.
            if m.get("landing_type") == "none" or m.get("seller_trust") == "none" or not has_active_link(p, plat):
                entry["not_shown"] += 1
                entry["not_shown_items"].append(
                    {
                        "id": p["id"],
                        "name": p["name"],
                        "landing_type": m.get("landing_type"),
                        "seller_trust": m.get("seller_trust"),
                        "note": m.get("note", ""),
                    }
                )
                continue
            entry["total"] += 1
            reasons = []
            lt = m.get("landing_type")
            if lt == "search":
                reasons.append("search_page")
            elif lt == "bundle":
                reasons.append("bundle_not_single")
            if m.get("seller_trust") == "unverified":
                reasons.append("unverified_seller")
            note = m.get("note", "")
            if any(k in note for k in REPLACEMENT_NOTE_KEYWORDS):
                reasons.append("different_model")
            if reasons:
                entry["replace_needed"] += 1
                for r in reasons:
                    entry["reasons"][r] += 1
                entry["items"].append(
                    {
                        "id": p["id"],
                        "name": p["name"],
                        "landing_type": lt,
                        "seller_trust": m.get("seller_trust"),
                        "reasons": reasons,
                    }
                )
            else:
                entry["ok"] += 1
        links[plat] = entry

    return {
        "as_of": as_of.isoformat(),
        "stale_days": stale_days,
        "total_products": len(data["products"]),
        "stale_count": len(stale),
        "stale": stale,
        "oldest_checked_at": oldest[1].isoformat() if oldest else None,
        "oldest_age_days": (as_of - oldest[1]).days if oldest else None,
        "next_due_on": next_due_on.isoformat() if next_due_on else None,
        "next_due_count": next_due_count,
        "link_replacement": links,
        "read_only_note": "확인·리포트 전용: 자동 품절 처리(in_stock 변경)·상품 삭제·파일 수정을 하지 않는다.",
    }


def render_stale_text(report):
    lr = report["link_replacement"]
    lines = [
        f"=== onepick 가격 노후·교체 링크 점검 (기준일 {report['as_of']} KST, 노후 기준 {report['stale_days']}일 이상) ===",
        f"- 가격 노후 상품: {report['stale_count']} / {report['total_products']}종",
    ]
    if report["oldest_checked_at"]:
        lines.append(
            f"  (가장 오래된 확인일 {report['oldest_checked_at']} · {report['oldest_age_days']}일 경과"
            + (
                f" · 다음 도래일 {report['next_due_on']} ({report['next_due_count']}종)"
                if report["next_due_on"]
                else ""
            )
            + ")"
        )
    c, n = lr["coupang"], lr["naver"]
    total_needed = c["replace_needed"] + n["replace_needed"]
    total_links = c["total"] + n["total"]
    total_not_shown = c["not_shown"] + n["not_shown"]
    lines.append(
        f"- 노출 링크: 쿠팡 {c['total']}개 · 네이버 {n['total']}개 (총 {total_links}개) · 비노출 {total_not_shown}개"
        f"(네이버 {n['not_shown']}개·쿠팡 {c['not_shown']}개)"
    )
    lines.append(f"- 교체 필요한 링크: 쿠팡 {c['replace_needed']}개 · 네이버 {n['replace_needed']}개 (총 {total_needed} / {total_links}개)")
    for plat, e, label in (("coupang", c, "쿠팡"), ("naver", n, "네이버")):
        parts = [
            f"{REPLACEMENT_REASON_LABELS[k]} {v}"
            for k, v in e["reasons"].items()
            if v
        ]
        lines.append(f"  - {label} (정상 {e['ok']} · 교체 필요 {e['replace_needed']} · 비노출 {e['not_shown']}): " + (", ".join(parts) if parts else "없음"))
    lines.append("")
    lines.append("[가격 노후 목록 (14일+)]")
    if report["stale"]:
        for s in report["stale"]:
            lines.append(
                f"  - {s['name']} | {s['category']} | 확인일 {s['price_checked_at']} ({s['days_since_check']}일 경과) | {s['price_display']}"
            )
    else:
        lines.append("  없음")
    lines.append("")
    lines.append("[교체 필요 링크 목록]")
    any_item = False
    for plat, e, label in (("coupang", c, "쿠팡"), ("naver", n, "네이버")):
        for it in e["items"]:
            any_item = True
            rs = ", ".join(REPLACEMENT_REASON_LABELS[r] for r in it["reasons"])
            lines.append(
                f"  - {it['name']} | {label} | landing_type={it['landing_type']} · seller_trust={it['seller_trust']} | {rs}"
            )
    if not any_item:
        lines.append("  없음")
    lines.append("")
    lines.append("[비노출 링크 목록 (버튼 숨김·쿠팡 단독)]")
    any_hidden = False
    for plat, e, label in (("coupang", c, "쿠팡"), ("naver", n, "네이버")):
        for it in e["not_shown_items"]:
            any_hidden = True
            lines.append(f"  - {it['name']} | {label} | landing_type={it['landing_type']} · seller_trust={it['seller_trust']}")
    if not any_hidden:
        lines.append("  없음")
    lines.append("")
    lines.append("※ " + report["read_only_note"])
    return "\n".join(lines)


USAGE = """사용법:
  python3 build_categories.py                 카테고리 페이지·sitemap·llms.txt·index 버튼·catalog-compact.json 갱신
  python3 build_categories.py --check-stale   14일 경과 가격·교체 필요 링크 리포트만 출력(파일 수정 없음)
    --json            --check-stale 결과를 JSON으로 출력
    --today YYYY-MM-DD  기준일 지정(기본: 한국 시간 오늘)
    --stale-days N    노후 기준 일수(기본 14)
"""


def parse_args(argv):
    opts = {"check_stale": False, "json": False, "today": None, "stale_days": STALE_DAYS_DEFAULT}
    i = 0
    while i < len(argv):
        a = argv[i]
        if a == "--check-stale":
            opts["check_stale"] = True
        elif a == "--json":
            opts["json"] = True
        elif a == "--today":
            i += 1
            opts["today"] = argv[i]
        elif a.startswith("--today="):
            opts["today"] = a.split("=", 1)[1]
        elif a == "--stale-days":
            i += 1
            opts["stale_days"] = int(argv[i])
        elif a.startswith("--stale-days="):
            opts["stale_days"] = int(a.split("=", 1)[1])
        elif a in ("-h", "--help"):
            print(USAGE)
            sys.exit(0)
        else:
            print(f"unknown option: {a}\n{USAGE}", file=sys.stderr)
            sys.exit(2)
        i += 1
    return opts


BTN_RE = re.compile(
    r'^(?P<indent>[ \t]*)<a class="btn btn-(?P<platform>coupang|naver)"[^>]*\bhref="[^"]*"[^>]*\bdata-product="(?P<pid>[^"]+)"[^>]*>.*?</a>[ \t]*$'
)


def sync_index_buttons():
    """index.html의 제휴 버튼 <a>를 products.json 기준으로 다시 그린다(링크·data-* 속성 동기화).

    비노출(none 또는 빈 링크) 플랫폼은 index.html의 버튼과 바로 위 교체 주석을 제거해
    쿠팡 단독 버튼만 깔끔하게 남긴다.
    """
    path = ROOT / "index.html"
    text = path.read_text(encoding="utf-8")
    lines = text.split("\n")
    out = []
    stats = {"synced": 0, "removed": 0, "skipped": 0}

    for line in lines:
        m = BTN_RE.match(line)
        if not m:
            out.append(line)
            continue
        pid = m.group("pid")
        platform = m.group("platform")
        product = products_by_id.get(pid)
        if not product:
            stats["skipped"] += 1
            out.append(line)
            continue
        if has_active_link(product, platform):
            stats["synced"] += 1
            out.append(m.group("indent") + button_tag(product, product["category_id"], platform))
        else:
            stats["removed"] += 1
            if out and re.match(r'^\s*<!--\s*\d+-\d+\.', out[-1]):
                out.pop()

    result = "\n".join(out)
    if result != text:
        path.write_text(result, encoding="utf-8")
    print(
        f"index.html 제휴 버튼 {stats['synced']}개 동기화, {stats['removed']}개 제거(비노출), "
        f"{stats['skipped']}개 건너뜀, 변경={result != text}"
    )


def main():
    for cid, cat in CATEGORY_CONFIG.items():
        out_dir = ROOT / cid
        out_dir.mkdir(parents=True, exist_ok=True)
        out_path = out_dir / "index.html"
        out_path.write_text(render_page(cid, cat), encoding="utf-8")
        print(f"generated {out_path.relative_to(ROOT)} ({out_path.stat().st_size:,} bytes)")
    sitemap_path = ROOT / "sitemap.xml"
    sitemap = build_sitemap_xml()
    if not sitemap_path.exists() or sitemap_path.read_text(encoding="utf-8") != sitemap:
        sitemap_path.write_text(sitemap, encoding="utf-8")
        print(f"updated sitemap.xml ({sitemap.count('<loc>')} URLs, lastmod {META_DATE})")
    else:
        print("sitemap.xml unchanged")
    sync_llms_auto()
    sync_index_buttons()
    sync_catalog_compact()
    rep = collect_stale_report()
    lr = rep["link_replacement"]
    print(
        f"가격 노후 점검({rep['stale_days']}일+): {rep['stale_count']}종 · "
        f"교체 필요 링크: 쿠팡 {lr['coupang']['replace_needed']}개·네이버 {lr['naver']['replace_needed']}개 "
        "(자세히: python3 build_categories.py --check-stale)"
    )


if __name__ == "__main__":
    opts = parse_args(sys.argv[1:])
    if opts["check_stale"]:
        report = collect_stale_report(opts["today"], opts["stale_days"])
        if opts["json"]:
            print(json.dumps(report, ensure_ascii=False, indent=2))
        else:
            print(render_stale_text(report))
    else:
        main()
