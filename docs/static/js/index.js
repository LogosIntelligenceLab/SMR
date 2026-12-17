function fallbackCopy(text) {
  const field = document.createElement("textarea");
  field.value = text;
  field.style.position = "fixed";
  field.style.opacity = "0";
  document.body.appendChild(field);
  field.select();
  const copied = document.execCommand("copy");
  field.remove();
  return copied;
}

async function copyBibTeX() {
  const citation = document.getElementById("bibtex-code");
  const button = document.querySelector(".copy-bibtex-btn");
  const label = button.querySelector(".copy-text");
  let copied = false;
  try {
    await navigator.clipboard.writeText(citation.textContent);
    copied = true;
  } catch {
    copied = fallbackCopy(citation.textContent);
  }
  label.textContent = copied ? "Copied!" : "Copy failed";
  window.setTimeout(() => {
    label.textContent = "Copy";
  }, 2000);
}

function scrollToTop() {
  window.scrollTo({
    top: 0,
    behavior: window.matchMedia("(prefers-reduced-motion: reduce)").matches
      ? "instant"
      : "smooth",
  });
}

document.addEventListener("DOMContentLoaded", () => {
  const toggle = document.querySelector(".nav-toggle");
  const menu = document.querySelector(".nav-links");
  const links = document.querySelectorAll(".nav-links a, .toc a");
  const sections = [...document.querySelectorAll("main section[id]")];
  const progress = document.querySelector(".scroll-progress");
  const topButton = document.querySelector(".scroll-to-top");
  function closeMenu() {
    menu.classList.remove("open");
    toggle.setAttribute("aria-expanded", "false");
  }
  toggle.addEventListener("click", () => {
    toggle.setAttribute("aria-expanded", String(menu.classList.toggle("open")));
  });
  menu.addEventListener("click", (event) => {
    if (event.target.closest("a")) closeMenu();
  });
  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && menu.classList.contains("open")) {
      closeMenu();
      toggle.focus();
    }
  });
  const hero = document.getElementById("top");
  document.body.classList.add("navigation-ready");
  function updateScroll() {
    const reading = hero.getBoundingClientRect().bottom <= 0;
    document.body.classList.toggle("reading-content", reading);
    if (!reading) closeMenu();
    const distance = document.documentElement.scrollHeight - window.innerHeight;
    progress.style.width = `${distance > 0 ? Math.min(100, (window.scrollY / distance) * 100) : 0}%`;
    topButton.classList.toggle("visible", window.scrollY > 480);
    let current = "";
    sections.forEach((section) => {
      if (section.getBoundingClientRect().top <= 160) current = section.id;
    });
    links.forEach((link) => {
      const active = link.getAttribute("href") === `#${current}`;
      link.classList.toggle("active", active);
      if (active) link.setAttribute("aria-current", "location");
      else link.removeAttribute("aria-current");
    });
  }
  window.addEventListener("scroll", updateScroll, { passive: true });
  window.addEventListener("resize", updateScroll);
  updateScroll();
});

// Enable autoplay only in view so the gallery does not fetch every MP4 at startup.
document.addEventListener("DOMContentLoaded", () => {
  const visible = new Set();
  function updateClip(clip) {
    clip.autoplay = visible.has(clip) && !document.hidden;
    if (clip.autoplay) {
      clip.muted = true;
      // Native controls remain available when browser settings block autoplay.
      clip.play().catch(() => {});
    } else {
      clip.pause();
    }
  }
  const observer = new IntersectionObserver(entries => {
    for (const entry of entries) {
      const clip = entry.target;
      if (entry.isIntersecting) visible.add(clip);
      else visible.delete(clip);
      updateClip(clip);
    }
  });
  document.querySelectorAll(".demo-card video").forEach(clip => observer.observe(clip));
  document.addEventListener("visibilitychange", () => visible.forEach(updateClip));
});

// Featured video and teleoperation selector.
document.addEventListener("DOMContentLoaded", () => {
  const video = document.getElementById("hero-video");
  const playback = document.getElementById("hero-playback");
  const error = document.getElementById("hero-video-error");
  const picker = document.querySelector(".rollout-selector");
  const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)");
  let wantsPlayback = !reducedMotion.matches && !navigator.connection?.saveData;
  let visible = true;
  function updateLabel() {
    playback.textContent = video.paused ? "Play video" : "Pause video";
    playback.setAttribute(
      "aria-label",
      video.paused ? "Play featured video" : "Pause featured video",
    );
  }
  function playWhenVisible() {
    if (wantsPlayback && visible && !document.hidden)
      video.play().catch(updateLabel);
    else video.pause();
  }
  video.addEventListener("play", updateLabel);
  video.addEventListener("pause", updateLabel);
  video.addEventListener("loadedmetadata", playWhenVisible);
  video.addEventListener("error", () => {
    error.hidden = false;
    wantsPlayback = false;
    updateLabel();
  });
  playback.addEventListener("click", () => {
    wantsPlayback = video.paused;
    playWhenVisible();
  });
  document.querySelectorAll("#demos video[data-label]").forEach(clip => {
    const button = document.createElement("button");
    button.type = "button";
    button.textContent = clip.dataset.label;
    button.setAttribute("aria-pressed", String(video.src === clip.src));
    button.addEventListener("click", () => {
      for (const item of picker.children) {
        item.setAttribute("aria-pressed", String(button === item));
      }
      document.getElementById("hero-clip-label").textContent = clip.getAttribute("aria-label");
      if (video.src === clip.src && !video.error) return;
      error.hidden = true;
      video.pause();
      video.poster = clip.poster;
      video.src = clip.src;
      video.load();
      playWhenVisible();
    });
    picker.append(button);
  });
  new IntersectionObserver(
    (entries) => {
      visible = entries[0].isIntersecting;
      playWhenVisible();
    },
    { threshold: 0.1 },
  ).observe(document.getElementById("top"));
  document.addEventListener("visibilitychange", playWhenVisible);
  reducedMotion.addEventListener("change", () => {
    wantsPlayback = !reducedMotion.matches && !navigator.connection?.saveData;
    playWhenVisible();
  });
  updateLabel();
  playWhenVisible();
});

// Fit the entire figure first. A second click exposes native detail on narrow screens.
const viewer = document.getElementById("figure-viewer");
const zoom = document.getElementById("zoom-toggle");
const enlarged = viewer.querySelector("img");
const viewport = viewer.querySelector(".viewer-scroll");
function setZoom(active) {
  viewer.classList.toggle("zoomed", active);
  zoom.setAttribute("aria-pressed", String(active));
  zoom.textContent = active ? "Fit image" : "Zoom in";
  viewport.scrollTo(0, 0);
}
function toggleZoom() {
  setZoom(!viewer.classList.contains("zoomed"));
}
document.querySelectorAll(".figure-frame img").forEach(img => {
  const button = document.createElement("button");
  button.type = "button";
  button.className = "figure-trigger";
  button.setAttribute("aria-label", "Enlarge " + img.alt);
  button.setAttribute("aria-haspopup", "dialog");
  img.replaceWith(button);
  button.append(img);
  button.addEventListener("click", () => {
    enlarged.src = img.src;
    enlarged.alt = img.alt;
    viewer.showModal();
    setZoom(false);
  });
});
zoom.addEventListener("click", toggleZoom);
enlarged.addEventListener("click", toggleZoom);
document.getElementById("close-viewer").addEventListener("click", () => viewer.close());
viewer.addEventListener("click", event => {
  if (event.target === viewer || event.target === viewport) viewer.close();
});
