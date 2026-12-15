(function () {
  "use strict";

  var reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  function setupPopovers() {
    document.querySelectorAll("[data-popover]").forEach(function (popover) {
      var toggle = popover.querySelector("[data-popover-toggle]");
      var panel = popover.querySelector("[data-popover-panel]");
      if (!toggle || !panel) return;

      toggle.addEventListener("click", function (event) {
        event.stopPropagation();
        var isOpen = panel.classList.toggle("is-open");
        toggle.setAttribute("aria-expanded", isOpen ? "true" : "false");
        if (isOpen) {
          var firstLink = panel.querySelector("a, button");
          if (firstLink) firstLink.focus({ preventScroll: true });
        }
      });

      panel.addEventListener("click", function (event) {
        event.stopPropagation();
      });
    });

    document.addEventListener("click", function () {
      document.querySelectorAll("[data-popover-panel].is-open").forEach(function (panel) {
        panel.classList.remove("is-open");
        var toggle = panel.parentElement.querySelector("[data-popover-toggle]");
        if (toggle) toggle.setAttribute("aria-expanded", "false");
      });
    });
  }

  function setupMobileSheet() {
    var sheet = document.querySelector("[data-sheet]");
    if (!sheet) return;

    var openButton = document.querySelector("[data-sheet-open]");
    var closeButtons = sheet.querySelectorAll("[data-sheet-close]");
    var panel = sheet.querySelector(".mobile-sheet__panel");
    var lastFocused = null;

    function openSheet() {
      lastFocused = document.activeElement;
      sheet.classList.add("is-open");
      sheet.setAttribute("aria-hidden", "false");
      document.body.classList.add("sheet-open");
      if (openButton) openButton.setAttribute("aria-expanded", "true");
      window.setTimeout(function () {
        var firstLink = sheet.querySelector("a, button");
        if (firstLink) firstLink.focus({ preventScroll: true });
      }, 180);
    }

    function closeSheet() {
      sheet.classList.remove("is-open");
      sheet.setAttribute("aria-hidden", "true");
      document.body.classList.remove("sheet-open");
      if (openButton) openButton.setAttribute("aria-expanded", "false");
      if (lastFocused) lastFocused.focus({ preventScroll: true });
    }

    if (openButton) openButton.addEventListener("click", openSheet);
    closeButtons.forEach(function (button) {
      button.addEventListener("click", closeSheet);
    });

    document.addEventListener("keydown", function (event) {
      if (event.key === "Escape") {
        if (sheet.classList.contains("is-open")) {
          closeSheet();
        }
        document.querySelectorAll("[data-popover-panel].is-open").forEach(function (popover) {
          popover.classList.remove("is-open");
          var toggle = popover.parentElement.querySelector("[data-popover-toggle]");
          if (toggle) toggle.setAttribute("aria-expanded", "false");
        });
      }
      if (event.key === "Tab" && sheet.classList.contains("is-open") && panel) {
        var focusable = panel.querySelectorAll(
          'a[href], button:not([disabled]), input, textarea, select, [tabindex]:not([tabindex="-1"])'
        );
        if (!focusable.length) return;
        var first = focusable[0];
        var last = focusable[focusable.length - 1];
        if (event.shiftKey && document.activeElement === first) {
          event.preventDefault();
          last.focus();
        } else if (!event.shiftKey && document.activeElement === last) {
          event.preventDefault();
          first.focus();
        }
      }
    });
  }

  function setupFlashDismiss() {
    document.querySelectorAll("[data-dismiss]").forEach(function (button) {
      button.addEventListener("click", function () {
        var flash = button.closest(".flash");
        if (!flash) return;
        flash.style.transition = "opacity 160ms ease, transform 160ms ease";
        flash.style.opacity = "0";
        flash.style.transform = "translateY(-4px)";
        window.setTimeout(function () { flash.remove(); }, 170);
      });
    });
  }

  function setupDemoFill() {
    document.querySelectorAll("[data-demo-fill]").forEach(function (button) {
      button.addEventListener("click", function () {
        var email = document.getElementById("email");
        var password = document.getElementById("password");
        if (email) {
          email.value = button.getAttribute("data-demo-email") || "";
          email.dispatchEvent(new Event("input", { bubbles: true }));
        }
        if (password) {
          password.value = button.getAttribute("data-demo-password") || "";
          password.dispatchEvent(new Event("input", { bubbles: true }));
          password.focus();
        }
      });
    });
  }

  function setupConfirmations() {
    document.querySelectorAll("form[data-confirm]").forEach(function (form) {
      form.addEventListener("submit", function (event) {
        var message = form.getAttribute("data-confirm") || "Are you sure?";
        if (!window.confirm(message)) {
          event.preventDefault();
        }
      });
    });
  }

  function setupInterestScroll() {
    document.querySelectorAll("[data-interest-scroll]").forEach(function (link) {
      link.addEventListener("click", function (event) {
        var target = document.querySelector(link.getAttribute("href"));
        if (!target) return;
        event.preventDefault();
        target.scrollIntoView({ behavior: reduceMotion ? "auto" : "smooth", block: "start" });
        target.classList.add("is-highlighted");
        window.setTimeout(function () {
          target.classList.remove("is-highlighted");
        }, 1900);
        if (history.pushState) {
          history.pushState(null, "", "#interest");
        }
        var textarea = target.querySelector("textarea");
        if (textarea) {
          window.setTimeout(function () {
            textarea.focus({ preventScroll: true });
          }, reduceMotion ? 0 : 420);
        }
      });
    });
  }

  function setupCharCounts() {
    document.querySelectorAll("[data-char-count]").forEach(function (input) {
      var form = input.closest("form");
      var output = form ? form.querySelector("[data-char-output]") : null;
      if (!output) return;
      var limit = Number(input.getAttribute("maxlength")) || 2000;

      function update() {
        output.textContent = input.value.length + "/" + limit;
      }

      input.addEventListener("input", update);
      update();
    });
  }

  function setupChatScroll() {
    var stream = document.querySelector("[data-chat-stream]");
    if (!stream) return;

    if (window.location.hash && window.location.hash.indexOf("#message-") === 0) {
      var target = document.getElementById(window.location.hash.slice(1));
      if (target && stream.contains(target)) {
        stream.scrollTop = Math.max(0, target.offsetTop - stream.offsetTop - 20);
        return;
      }
    }
    stream.scrollTop = stream.scrollHeight;
  }

  document.addEventListener("DOMContentLoaded", function () {
    setupPopovers();
    setupMobileSheet();
    setupFlashDismiss();
    setupDemoFill();
    setupConfirmations();
    setupInterestScroll();
    setupCharCounts();
    setupChatScroll();
  });
})();
