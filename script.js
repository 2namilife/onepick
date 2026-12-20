/* 스펙픽 — 최소 동작만 담당합니다. */
(function () {
  "use strict";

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
