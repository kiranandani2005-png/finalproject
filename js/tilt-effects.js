/**
 * Smart Agriculture - Interactive 3D Perspective Tilt & Specular Lighting
 * Pure vanilla JavaScript with 60fps hardware-accelerated transforms.
 * Automatically disabled on touch screens and when reduced-motion is requested.
 */
(function () {
  "use strict";

  const isReducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const isTouchDevice = "ontouchstart" in window || navigator.maxTouchPoints > 0;

  if (isReducedMotion || isTouchDevice) return;

  function initTiltOnElement(el, maxTilt = 10) {
    let bounds;

    function onMouseEnter() {
      bounds = el.getBoundingClientRect();
      el.style.transition = "transform 0.1s ease-out, box-shadow 0.2s ease";
    }

    function onMouseMove(e) {
      if (!bounds) bounds = el.getBoundingClientRect();
      const mouseX = e.clientX - bounds.left;
      const mouseY = e.clientY - bounds.top;

      const xPercent = mouseX / bounds.width;
      const yPercent = mouseY / bounds.height;

      const rotateX = (0.5 - yPercent) * (maxTilt * 2);
      const rotateY = (xPercent - 0.5) * (maxTilt * 2);

      el.style.transform = `perspective(1200px) rotateX(${rotateX.toFixed(2)}deg) rotateY(${rotateY.toFixed(2)}deg) translateZ(8px) scale3d(1.015, 1.015, 1.015)`;

      // Dynamic specular highlight reflection
      const glare = el.querySelector(".card-specular-glare");
      if (glare) {
        glare.style.background = `radial-gradient(circle at ${xPercent * 100}% ${yPercent * 100}%, rgba(255, 255, 255, 0.25) 0%, transparent 65%)`;
      }
    }

    function onMouseLeave() {
      el.style.transition = "transform 0.5s var(--ease-spring, cubic-bezier(0.16, 1, 0.3, 1)), box-shadow 0.4s ease";
      el.style.transform = "perspective(1200px) rotateX(0deg) rotateY(0deg) translateZ(0px) scale3d(1, 1, 1)";
      const glare = el.querySelector(".card-specular-glare");
      if (glare) {
        glare.style.background = "transparent";
      }
    }

    el.addEventListener("mouseenter", onMouseEnter);
    el.addEventListener("mousemove", onMouseMove);
    el.addEventListener("mouseleave", onMouseLeave);
  }

  function initAll() {
    const cards = document.querySelectorAll(".portal-3d-card, .auth-container, [data-tilt]");
    cards.forEach((c) => {
      // Add specular glare layer if not present
      if (!c.querySelector(".card-specular-glare")) {
        const glare = document.createElement("div");
        glare.className = "card-specular-glare";
        glare.style.position = "absolute";
        glare.style.inset = "0";
        glare.style.pointerEvents = "none";
        glare.style.borderRadius = "inherit";
        glare.style.zIndex = "3";
        c.style.position = c.style.position || "relative";
        c.appendChild(glare);
      }
      initTiltOnElement(c);
    });
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", initAll);
  } else {
    initAll();
  }

  window.initTiltEffects = initAll;
})();
