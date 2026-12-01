const scenes = Array.from(document.querySelectorAll(".scene"));
const steps = Array.from(document.querySelectorAll(".route ol a"));
const menu = document.querySelector(".jump-menu");
const menuLinks = Array.from(menu.querySelectorAll("nav a"));
const back = document.querySelector("#back-link");
const motion = document.querySelector("#motion-toggle");
const systemMotion = window.matchMedia("(prefers-reduced-motion: reduce)");
let current = 0;
let manualMotion = false;

try {
  manualMotion = localStorage.getItem("portfolio-reduced-motion") === "true";
} catch {
  // The motion control also works when storage is unavailable.
}

function updateMotion() {
  const reduced = manualMotion || systemMotion.matches;
  document.body.dataset.motion = reduced ? "reduced" : "full";
  motion.setAttribute("aria-pressed", String(reduced));
  motion.disabled = systemMotion.matches;
  motion.title = systemMotion.matches ? "Reduced motion is enabled in your system settings." : "";
}

function setArrivalPrompt(scene, showPrompt) {
  const heading = scene.querySelector(showPrompt ? ".scene-prompt h2" : ".section-panel h2");
  scene.classList.toggle("awaiting-reveal", showPrompt);
  scene.classList.remove("is-revealing");
  scene.setAttribute("aria-labelledby", heading.id);
}

function renderScene(index, { intro = false, animate = false } = {}) {
  current = index;
  document.body.dataset.view = "journey";

  for (const [position, scene] of scenes.entries()) {
    const active = position === index;
    scene.classList.toggle("active", active);
    scene.classList.toggle("is-arriving", active && animate);
    setArrivalPrompt(scene, active && position > 0 && intro);
    steps[position].classList.toggle("visited", position < index);
    if (active) steps[position].setAttribute("aria-current", "step");
    else steps[position].removeAttribute("aria-current");
  }

  back.hidden = index === 0;
  back.href = "#" + scenes[Math.max(0, index - 1)].id;
}

function focusScene() {
  const scene = scenes[current];
  const heading = current === 0
    ? scene.querySelector("h1")
    : document.getElementById(scene.getAttribute("aria-labelledby"));
  heading.focus({ preventScroll: true });
  window.scrollTo(0, 0);
}

function openLocation(options = {}) {
  const fragment = location.hash.slice(1);
  const index = scenes.findIndex(scene => scene.id === fragment);
  let activeLink = location.hash || "#welcome";

  if (fragment === "portfolio") {
    document.body.dataset.view = "all";
    for (const scene of scenes) {
      setArrivalPrompt(scene, false);
      scene.classList.remove("is-arriving");
    }
    if (options.focus) {
      document.querySelector("#portfolio").focus({ preventScroll: true });
      window.scrollTo(0, 0);
    }
  } else if (fragment === "references" || /^ref-[1-6]$/.test(fragment)) {
    const sourceView = history.state?.portfolioView ?? "journey";
    document.body.dataset.view = sourceView;
    if (sourceView === "journey") renderScene(history.state?.portfolioScene ?? 0);
    const target = document.getElementById(fragment);
    if (options.focus) {
      const focusTarget = fragment === "references" ? document.querySelector("#references-title") : target;
      focusTarget.focus({ preventScroll: true });
    }
    requestAnimationFrame(() => target.scrollIntoView({ block: fragment === "references" ? "start" : "nearest" }));
    activeLink = "#references";
  } else {
    renderScene(index < 0 ? 0 : index, {
      intro: options.intro,
      animate: options.animate && index !== current,
    });
    if (options.focus) focusScene();
  }

  for (const link of menuLinks) {
    if (link.hash === activeLink) link.setAttribute("aria-current", "location");
    else link.removeAttribute("aria-current");
  }
}

document.addEventListener("click", event => {
  const link = event.target.closest("a[href^='#']");
  if (!menu.contains(event.target)) menu.open = false;
  if (!link || event.defaultPrevented || event.button !== 0 || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;

  event.preventDefault();
  menu.open = false;
  const intro = link.hasAttribute("data-advance");
  const sourceState = { portfolioView: document.body.dataset.view, portfolioScene: current };
  if (location.hash !== link.hash) history.pushState(sourceState, "", link.hash);
  openLocation({ intro, animate: intro, focus: true });
});

document.addEventListener("keydown", event => {
  if (event.key === "Escape" && menu.open) {
    menu.open = false;
    menu.querySelector("summary").focus();
  }
});

for (const button of document.querySelectorAll("[data-reveal]")) {
  button.addEventListener("click", () => {
    const scene = button.closest(".scene");
    setArrivalPrompt(scene, false);
    scene.classList.remove("is-arriving");
    scene.classList.add("is-revealing");
    focusScene();
  });
}

motion.addEventListener("click", () => {
  manualMotion = !manualMotion;
  try {
    localStorage.setItem("portfolio-reduced-motion", String(manualMotion));
  } catch {
    // The setting still applies until the page closes.
  }
  updateMotion();
});

systemMotion.addEventListener("change", updateMotion);
window.addEventListener("hashchange", () => openLocation({ focus: true }));
document.querySelector("#print-portfolio").addEventListener("click", () => window.print());
updateMotion();
openLocation();
