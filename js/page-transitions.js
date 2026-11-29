/**
 * Smart Agriculture - Cinematic Page Transitions
 * Delivers graceful fade-and-slide page transitions without breaking browser navigation,
 * bookmarks, deep links, or form submissions. Respects prefers-reduced-motion.
 */
(function () {
  "use strict";

  const isReducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  // Add curtain overlay if not already in document
  let curtain = document.querySelector(".page-transition-curtain");
  if (!curtain && !isReducedMotion) {
    curtain = document.createElement("div");
    curtain.className = "page-transition-curtain";
    document.body.appendChild(curtain);
  }

  // Handle Entrance
  function handleEntrance() {
    if (isReducedMotion) return;
    if (curtain) {
      curtain.classList.remove("active");
    }
    const mainEl = document.querySelector(".auth-container, .landing-page-wrap, .dash-wrap, .fd-main, main");
    if (mainEl && !mainEl.classList.contains("animate-entrance")) {
      mainEl.classList.add("animate-entrance");
    }
  }

  // Intercept local page links smoothly
  function attachLinkInterceptors() {
    if (isReducedMotion) return;

    document.addEventListener("click", function (e) {
      const link = e.target.closest("a");
      if (!link) return;

      const href = link.getAttribute("href");
      if (!href) return;

      // Ignore external, anchors, javascript, or blank targets
      if (
        href.startsWith("#") ||
        href.startsWith("javascript:") ||
        href.startsWith("mailto:") ||
        href.startsWith("tel:") ||
        href.startsWith("http://") ||
        href.startsWith("https://") ||
        link.getAttribute("target") === "_blank" ||
        e.ctrlKey || e.metaKey || e.shiftKey
      ) {
        return;
      }

      // Check if target is a known local page/portal
      const isLocalRoute = (
        href.includes("login") ||
        href.includes("dashboard") ||
        href.includes("register") ||
        href === "/" ||
        href === "index.html" ||
        href.includes("policy") ||
        href.includes("terms") ||
        href.includes("contact")
      );

      if (!isLocalRoute) return;

      e.preventDefault();
      if (curtain) {
        curtain.classList.add("active");
      }

      setTimeout(function () {
        window.location.href = href;
      }, 240);
    });
  }

  // Handle browser back/forward cache
  window.addEventListener("pageshow", function (e) {
    if (curtain) {
      curtain.classList.remove("active");
    }
    handleEntrance();
  });

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", function () {
      handleEntrance();
      attachLinkInterceptors();
    });
  } else {
    handleEntrance();
    attachLinkInterceptors();
  }
})();
