// Kaizen Photos by Bernie: menu, home video control, gallery lightbox and contact form.
"use strict";

// Mobile menu
const toggle = document.querySelector(".nav-toggle");
const nav = document.getElementById("site-nav");
if (toggle && nav) {
  toggle.addEventListener("click", () => {
    const open = toggle.getAttribute("aria-expanded") === "true";
    toggle.setAttribute("aria-expanded", String(!open));
    nav.classList.toggle("open", !open);
  });
}

// Home background video: pause button, and respect "reduce motion" settings
const video = document.querySelector(".hero-video");
const videoBtn = document.querySelector(".video-toggle");
if (video && videoBtn) {
  const setPaused = (paused) => {
    if (paused) video.pause(); else video.play().catch(() => {});
    videoBtn.setAttribute("aria-pressed", String(paused));
    videoBtn.textContent = paused ? "Play video" : "Pause video";
  };
  if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) setPaused(true);
  videoBtn.addEventListener("click", () => setPaused(!video.paused));
}

// Gallery lightbox (the links still open the full photo if JavaScript is off)
const gallery = document.querySelector(".gallery");
const box = document.querySelector(".lightbox");
if (gallery && box && typeof box.showModal === "function") {
  const links = Array.from(gallery.querySelectorAll("a"));
  const img = document.createElement("img");
  box.prepend(img);
  const count = box.querySelector(".lightbox-count");
  let index = 0;

  const show = (i) => {
    index = (i + links.length) % links.length;
    const link = links[index];
    img.src = link.href;
    img.alt = link.querySelector("img").alt;
    count.textContent = `${index + 1} / ${links.length}`;
    // Load the next photo early so arrowing through feels instant.
    new Image().src = links[(index + 1) % links.length].href;
  };

  links.forEach((link, i) => {
    link.addEventListener("click", (e) => {
      e.preventDefault();
      show(i);
      box.showModal();
    });
  });

  box.querySelector(".lb-close").addEventListener("click", () => box.close());
  box.querySelector(".lb-prev").addEventListener("click", () => show(index - 1));
  box.querySelector(".lb-next").addEventListener("click", () => show(index + 1));
  box.addEventListener("keydown", (e) => {
    if (e.key === "ArrowLeft") show(index - 1);
    if (e.key === "ArrowRight") show(index + 1);
  });
  box.addEventListener("click", (e) => { if (e.target === box) box.close(); });
  box.addEventListener("close", () => links[index].focus());

  // Swipe left or right on touch screens
  let startX = null;
  box.addEventListener("touchstart", (e) => { startX = e.touches[0].clientX; }, { passive: true });
  box.addEventListener("touchend", (e) => {
    if (startX === null) return;
    const dx = e.changedTouches[0].clientX - startX;
    if (Math.abs(dx) > 50) show(index + (dx < 0 ? 1 : -1));
    startX = null;
  });
}

// Contact form: send without leaving the page
const form = document.querySelector(".contact-form");
if (form) {
  const status = form.querySelector(".form-status");
  const button = form.querySelector('button[type="submit"]');
  const say = (text, kind) => {
    status.textContent = text;
    status.className = `form-status ${kind}`;
  };

  const sent = new URLSearchParams(location.search).get("sent");
  if (sent === "1") say("Thank you! Your message was sent.", "ok");
  if (sent === "0") say("Sorry, your message could not be sent. Please check every field and try again.", "error");

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    button.disabled = true;
    say("Sending…", "");
    try {
      const res = await fetch(form.action, {
        method: "POST",
        headers: { Accept: "application/json" },
        body: new FormData(form),
      });
      const data = await res.json().catch(() => ({}));
      if (res.ok) {
        form.reset();
        say("Thank you! Your message was sent.", "ok");
      } else {
        say(data.error || "Sorry, your message could not be sent. Please try again later.", "error");
      }
    } catch {
      say("Sorry, your message could not be sent. Please check your connection and try again.", "error");
    } finally {
      button.disabled = false;
    }
  });
}
