const portfolioSkillIcons = {
  "django": ["devicon", "django-plain"],
  "flask": ["devicon", "flask-original"],
  "html5": ["devicon", "html5-plain"],
  "css3": ["devicon", "css3-plain"],
  "tailwind css": ["devicon", "tailwindcss-original"],
  "bootstrap": ["devicon", "bootstrap-plain"],
  "htmx": ["lucide", "zap"],
  "alpine.js": ["devicon", "alpinejs-original"],
  "javascript": ["devicon", "javascript-plain"],
  "typescript": ["devicon", "typescript-plain"],
  "react": ["devicon", "react-original"],
  "node.js": ["devicon", "nodejs-plain"],
  "gsap": ["devicon", "gsap-plain"],
  "motion": ["lucide", "move"],
  "python": ["devicon", "python-plain"],
  "sqlite": ["devicon", "sqlite-plain"],
  "redis": ["devicon", "redis-plain"],
  "linux": ["devicon", "linux-plain"],
  "vercel": ["devicon", "vercel-original"],
  "hostinger vps": ["lucide", "server"],
  "heroku": ["devicon", "heroku-plain"],
  "git & github": ["devicon", "github-original"],
  "pwa": ["lucide", "smartphone"],
  "prompt engineering": ["lucide", "brain"],
  "ai tools integration": ["lucide", "brain-circuit"],
  "whatsapp automation": ["lucide", "message-circle"],
  "rest apis": ["lucide", "network"],
  "web scraping": ["lucide", "scan-search"],
  "database management (sql)": ["lucide", "database"],
  "opencv": ["devicon", "opencv-plain"],
  "numpy": ["devicon", "numpy-plain"],
  "pandas": ["devicon", "pandas-plain"],
  "pyfirmata": ["lucide", "cpu"],
  "esp32": ["lucide", "cpu"],
  "arduino": ["devicon", "arduino-plain"],
  "data structures & algorithms (learning)": ["lucide", "binary"],
  "python-learning": ["devicon","python-plain"]
};

const portfolioHobbyIcons = {
  "chess": "chess-knight",
  "cricket": "trophy",
  "football": "trophy",
  "gaming": "gamepad-2",
  "photography": "camera",
  "music": "music",
  "reading": "book-open",
  "travelling": "compass",
  "travel": "compass",
  "coding": "code-2",
  "drawing": "palette",
  "painting": "palette",
  "dancing": "music",
  "singing": "mic",
  "writing": "pen-line",
  "cooking": "cooking-pot",
  "badminton": "trophy",
  "fitness": "dumbbell",
  "video editing": "clapperboard",
  "technology": "cpu",
};

function normalizePortfolioLabel(value) {
  return value.trim().toLowerCase().replace(/\s+/g, " ");
}

function setCodeFallback(icon) {
  icon.removeAttribute("data-lucide");
  icon.className = "bcet-skill-icon bcet-code-fallback";
  icon.textContent = "</> ";
  icon.setAttribute("aria-label", "Code");
}

function renderPortfolioSkillIcons() {
  // Programming languages and skills
  document.querySelectorAll(".bcet-skill-icon").forEach((icon) => {
    const label = normalizePortfolioLabel(
      icon.dataset.skillIcon ||
      icon.parentElement?.querySelector("span")?.textContent ||
      ""
    );

    const mapping = portfolioSkillIcons[label];

    icon.removeAttribute("data-lucide");
    icon.className = "bcet-skill-icon";
    icon.textContent = "";

    if (mapping) {
      const [type, name] = mapping;

      if (type === "lucide") {
        icon.setAttribute("data-lucide", name);
      } else {
        icon.classList.add(`devicon-${name}`);
        icon.dataset.deviconFallback = "true";
      }
    } else {
      // Unknown skill: try Devicon using the normalized name.
      const candidate = label
        .replace(/\+/g, "plus")
        .replace(/#/g, "sharp")
        .replace(/[^a-z0-9]+/g, "");

      icon.classList.add(`devicon-${candidate}-plain`);
      icon.dataset.deviconFallback = "true";
      icon.dataset.deviconCandidate = candidate;
    }
  });

  // Hobbies: Lucide first, then Devicon, then heart.
  document.querySelectorAll(".bcet-hobby-icon").forEach((icon) => {
    const label = normalizePortfolioLabel(icon.dataset.hobbyIcon || "");
    const lucideName = portfolioHobbyIcons[label];

    icon.removeAttribute("data-lucide");
    icon.className = "bcet-hobby-icon";
    icon.textContent = "";

    if (lucideName) {
      icon.setAttribute("data-lucide", lucideName);
    } else {
      const candidate = label.replace(/[^a-z0-9]+/g, "");
      icon.classList.add(`devicon-${candidate}-plain`);
      icon.dataset.hobbyFallback = "true";
      icon.dataset.deviconCandidate = candidate;
    }
  });

  if (window.lucide) {
    window.lucide.createIcons();
  }

  // Check whether Devicon actually rendered a visible glyph.
  requestAnimationFrame(() => {
    document.querySelectorAll(
      '[data-devicon-fallback="true"], [data-hobby-fallback="true"]'
    ).forEach((icon) => {
      const styles = getComputedStyle(icon, "::before");
      const glyph = styles.content;

      if (
        !glyph ||
        glyph === "none" ||
        glyph === "normal" ||
        glyph === '""' ||
        glyph === "''"
      ) {
        if (icon.classList.contains("bcet-hobby-icon")) {
          icon.className = "bcet-hobby-icon";
          icon.removeAttribute("data-hobby-fallback");
          icon.removeAttribute("data-devicon-candidate");
          icon.setAttribute("data-lucide", "heart");
        } else {
          setCodeFallback(icon);
        }
      }

      icon.removeAttribute("data-devicon-fallback");
      icon.removeAttribute("data-hobby-fallback");
    });

    if (window.lucide) {
      window.lucide.createIcons();
    }
  });
}

if (document.readyState === "loading") {
  document.addEventListener("DOMContentLoaded", renderPortfolioSkillIcons);
} else {
  renderPortfolioSkillIcons();
}
