/* 스펙픽(SpecPick) — 최소 동작과 GA4 제휴 클릭 추적 스텁 */
(function () {
  "use strict";

  /* ── GA4 측정 ID (이 한 줄만 바꾸면 추적이 켜집니다) ───────────────────
     "G-XXXXXXXXXX" 형식의 측정 ID를 넣으세요. 비어 있으면 gtag 스크립트를
     불러오지 않고 클릭 이벤트도 조용히 보내지 않습니다(외부 요청 없음).
     HTML에서 window.ONEPICK_GA4_ID (또는 window.GA_MEASUREMENT_ID)를
     먼저 지정해도 됩니다. */
  window.ONEPICK_GA4_ID = window.ONEPICK_GA4_ID || "G-MXPRYY3BVK";
  var GA4_MEASUREMENT_ID = window.ONEPICK_GA4_ID || window.GA_MEASUREMENT_ID || "";
  /* ──────────────────────────────────────────────────────────────────── */

  var GA4_ID_RE = /^G-[A-Za-z0-9]+$/;
  var ga4Id = String(GA4_MEASUREMENT_ID || "").trim();
  var ga4Ready = false;

  function initGA4(id) {
    var s = document.createElement("script");
    s.async = true;
    s.src = "https://www.googletagmanager.com/gtag/js?id=" + encodeURIComponent(id);
    document.head.appendChild(s);
    window.dataLayer = window.dataLayer || [];
    window.gtag = window.gtag || function () { window.dataLayer.push(arguments); };
    window.gtag("js", new Date());
    window.gtag("config", id);
    ga4Ready = true;
  }

  if (GA4_ID_RE.test(ga4Id)) {
    initGA4(ga4Id);
  }

  // 제휴 버튼 클릭 → GA4 affiliate_click 이벤트
  // 파라미터: category, product_id, platform(coupang|naver), landing_type, page_path
  // GA4 측정 ID가 비어 있으면 아무 것도 보내지 않는다(no-op).
  document.addEventListener("click", function (event) {
    if (!ga4Ready || typeof window.gtag !== "function") return;
    var link = event.target.closest ? event.target.closest("a[data-platform]") : null;
    if (!link) return;
    var platform = link.getAttribute("data-platform") || "";
    if (platform !== "coupang" && platform !== "naver") return;
    var landing = link.getAttribute("data-landing-type") || "unknown";
    if (landing !== "single" && landing !== "bundle" && landing !== "search") landing = "unknown";
    window.gtag("event", "affiliate_click", {
      category: link.getAttribute("data-category") || "",
      product_id: link.getAttribute("data-product-id") || link.getAttribute("data-product") || "",
      platform: platform,
      landing_type: landing,
      page_path: window.location.pathname
    });
  });

  // 스크롤 시 헤더에 경계선을 준다.
  var header = document.getElementById("site-header");
  if (header) {
    var onScroll = function () {
      header.classList.toggle("is-scrolled", window.scrollY > 8);
    };
    onScroll();
    window.addEventListener("scroll", onScroll, { passive: true });
  }

  // 제휴 링크 플레이스홀더가 남아 있으면 이동하지 않고 안내만 띄운다.
  // 링크를 실제 주소로 바꾸면 이 동작은 자동으로 사라진다.
  document.addEventListener("click", function (event) {
    var link = event.target.closest ? event.target.closest("a[href^='YOUR_'], a[href='']") : null;
    if (!link) return;
    event.preventDefault();
    showToast("이 제품의 구매 링크를 준비 중입니다. 곧 판매처로 연결됩니다.");
  });

  // 아직 제휴 링크가 없는 상품의 '링크 준비 중' 버튼: 이동하지 않고 안내만 띄운다.
  function pendingTarget(event) {
    return event.target.closest ? event.target.closest("[data-pending='true']") : null;
  }
  document.addEventListener("click", function (event) {
    if (!pendingTarget(event)) return;
    event.preventDefault();
    showToast("이 제품의 제휴 링크를 준비 중입니다. 링크가 발급되면 바로 연결됩니다.");
  });
  document.addEventListener("keydown", function (event) {
    if (event.key !== "Enter" && event.key !== " ") return;
    if (!pendingTarget(event)) return;
    event.preventDefault();
    showToast("이 제품의 제휴 링크를 준비 중입니다. 링크가 발급되면 바로 연결됩니다.");
  });

  var toastTimer = null;
  function showToast(message) {
    var toast = document.getElementById("sp-toast");
    if (!toast) {
      toast = document.createElement("div");
      toast.id = "sp-toast";
      toast.setAttribute("role", "status");
      toast.style.cssText = [
        "position:fixed", "left:50%", "bottom:24px", "transform:translateX(-50%)",
        "max-width:min(92vw,560px)", "z-index:200", "padding:12px 18px",
        "border-radius:12px", "background:#101828", "color:#fff",
        "font-size:.84rem", "line-height:1.5", "box-shadow:0 12px 32px rgba(16,24,40,.24)",
        "transition:opacity .2s ease", "opacity:0"
      ].join(";");
      document.body.appendChild(toast);
    }
    toast.textContent = message;
    requestAnimationFrame(function () { toast.style.opacity = "1"; });
    window.clearTimeout(toastTimer);
    toastTimer = window.setTimeout(function () { toast.style.opacity = "0"; }, 4200);
  }
})();
