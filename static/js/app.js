/**
 * SecondMission AI — Interactive UI Behaviors (Vanilla JS)
 * All content remains visible when JavaScript is disabled.
 */

document.addEventListener('DOMContentLoaded', () => {
  initNavbar();
  initScrollReveal();
  initHeroExampleRotator();
  initPreviewExampleSwap();
  initCountUpNumbers();
  initMatchScoreBars();
  initTranslateForm();
  initCopyButtons();
});

/**
 * Returns true when the user prefers reduced motion.
 */
function prefersReducedMotion() {
  return window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
}

/**
 * Sticky navbar scroll shadow, accessible hamburger menu, and smooth anchor offset.
 */
function initNavbar() {
  const navbar = document.getElementById('site-navbar');
  const navToggle = document.getElementById('nav-toggle');
  const navLinks = document.getElementById('nav-links');

  const updateScrollShadow = () => {
    if (!navbar) return;
    navbar.classList.toggle('is-scrolled', window.scrollY > 12);
  };
  updateScrollShadow();
  window.addEventListener('scroll', updateScrollShadow, { passive: true });

  const setMenuState = (open) => {
    if (!navToggle || !navLinks) return;
    navLinks.classList.toggle('is-open', open);
    navToggle.classList.toggle('is-active', open);
    navToggle.setAttribute('aria-expanded', String(open));
  };

  if (navToggle && navLinks) {
    navToggle.addEventListener('click', () => {
      setMenuState(!navLinks.classList.contains('is-open'));
    });

    navLinks.querySelectorAll('a').forEach((link) => {
      link.addEventListener('click', () => setMenuState(false));
    });

    document.addEventListener('keydown', (event) => {
      if (event.key === 'Escape' && navLinks.classList.contains('is-open')) {
        setMenuState(false);
        navToggle.focus();
      }
    });

    document.addEventListener('click', (event) => {
      if (navbar && navLinks.classList.contains('is-open') && !navbar.contains(event.target)) {
        setMenuState(false);
      }
    });

    window.addEventListener('resize', () => {
      if (window.innerWidth >= 769 && navLinks.classList.contains('is-open')) {
        setMenuState(false);
      }
    });
  }

  // Smooth anchor scrolling accounting for sticky navbar height
  document.querySelectorAll('a[href^="#"]').forEach((anchor) => {
    anchor.addEventListener('click', (event) => {
      const targetId = anchor.getAttribute('href');
      if (!targetId || targetId === '#') return;
      const targetEl = document.querySelector(targetId);
      if (!targetEl) return;

      event.preventDefault();
      const navOffset = navbar ? navbar.offsetHeight + 16 : 80;
      const top = targetEl.getBoundingClientRect().top + window.scrollY - navOffset;
      window.scrollTo({
        top: Math.max(0, top),
        behavior: prefersReducedMotion() ? 'auto' : 'smooth',
      });
    });
  });
}

/**
 * Play-once staggered scroll reveal using IntersectionObserver.
 * Adds hidden state only via JS so content is always visible without JS.
 */
function initScrollReveal() {
  const targets = document.querySelectorAll('[data-reveal]');
  if (!targets.length || prefersReducedMotion() || !('IntersectionObserver' in window)) {
    return;
  }

  targets.forEach((el) => {
    const delay = el.getAttribute('data-reveal-delay');
    if (delay) {
      el.style.setProperty('--reveal-delay', `${delay}ms`);
    }
    el.classList.add('reveal-pending');
  });

  const observer = new IntersectionObserver(
    (entries, obs) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          entry.target.classList.add('is-revealed');
          obs.unobserve(entry.target);
        }
      });
    },
    { threshold: 0.12, rootMargin: '0px 0px -24px 0px' }
  );

  targets.forEach((el) => observer.observe(el));
}

/**
 * Cycles through clearly labelled example translations under the hero tagline.
 */
function initHeroExampleRotator() {
  const phraseEl = document.getElementById('hero-rotating-example');
  if (!phraseEl || prefersReducedMotion()) return;

  const examples = [
    'Logistics supervisor → Supply Chain Operations',
    'Team lead → People & Operations Management',
    'Equipment inspector → Quality Assurance & Compliance',
    'Training coordinator → Workforce Development',
  ];

  let index = 0;
  setInterval(() => {
    phraseEl.classList.add('is-fading');
    setTimeout(() => {
      index = (index + 1) % examples.length;
      phraseEl.textContent = examples[index];
      phraseEl.classList.remove('is-fading');
    }, 200);
  }, 3600);
}

/**
 * Cycles the home page Example preview card through sample military -> civilian pairs.
 */
function initPreviewExampleSwap() {
  const flowEl = document.getElementById('preview-flow');
  const inputEl = document.getElementById('preview-input-text');
  const outputTitleEl = document.getElementById('preview-output-title');
  const outputDescEl = document.getElementById('preview-output-desc');
  const dots = document.querySelectorAll('[data-preview-index]');

  if (!flowEl || !inputEl || !outputTitleEl || !outputDescEl) return;

  const slides = [
    {
      input:
        '“Coordinated daily logistics readiness for a team, audited inventory compliance, and trained junior members on standard operating procedures.”',
      title: 'Supply Chain Operations & Team Leadership:',
      desc: 'Plain-language explanation, employer relevance, and a copy-ready resume statement grounded strictly in your input.',
    },
    {
      input:
        '“Troubleshot network hardware, enforced access controls, and documented incident steps for distributed staff.”',
      title: 'IT Systems Administration & Security Compliance:',
      desc: 'Translates technical readiness and protocol enforcement into civilian infrastructure and risk-control competencies.',
    },
    {
      input:
        '“Conducted scheduled equipment inspections, tracked parts availability, and mentored new technicians on safety standards.”',
      title: 'Quality Assurance & Maintenance Planning:',
      desc: 'Maps preventive inspection discipline and coaching into manufacturing, aviation, and operations roles.',
    },
  ];

  let currentIndex = 0;
  let timerId = null;
  let isPaused = false;

  const renderSlide = (nextIndex) => {
    currentIndex = nextIndex;
    const slide = slides[currentIndex];
    inputEl.textContent = slide.input;
    outputTitleEl.textContent = slide.title;
    outputDescEl.textContent = slide.desc;

    dots.forEach((dot, idx) => {
      const active = idx === currentIndex;
      dot.classList.toggle('is-active', active);
      dot.setAttribute('aria-pressed', String(active));
    });
  };

  const swapTo = (nextIndex) => {
    if (prefersReducedMotion()) {
      renderSlide(nextIndex);
      return;
    }
    flowEl.classList.add('is-swapping');
    setTimeout(() => {
      renderSlide(nextIndex);
      flowEl.classList.remove('is-swapping');
    }, 240);
  };

  dots.forEach((dot) => {
    dot.addEventListener('click', () => {
      const idx = Number(dot.getAttribute('data-preview-index'));
      if (!Number.isNaN(idx)) {
        swapTo(idx);
      }
    });
  });

  if (!prefersReducedMotion()) {
    const card = flowEl.closest('.preview-card');
    if (card) {
      card.addEventListener('mouseenter', () => { isPaused = true; });
      card.addEventListener('mouseleave', () => { isPaused = false; });
      card.addEventListener('focusin', () => { isPaused = true; });
      card.addEventListener('focusout', () => { isPaused = false; });
    }

    timerId = setInterval(() => {
      if (!isPaused) {
        swapTo((currentIndex + 1) % slides.length);
      }
    }, 4500);

    window.addEventListener('beforeunload', () => clearInterval(timerId));
  }
}

/**
 * Counts up real Django-rendered numeric values from 0 to their actual number.
 */
function initCountUpNumbers() {
  const counters = document.querySelectorAll('[data-count-up]');
  if (!counters.length || prefersReducedMotion()) return;

  const animateCount = (el) => {
    const raw = (el.textContent || '').trim();
    const target = parseInt(raw, 10);
    if (Number.isNaN(target) || target <= 0) return;

    const duration = 450;
    const start = performance.now();

    const step = (now) => {
      const progress = Math.min((now - start) / duration, 1);
      el.textContent = String(Math.round(target * progress));
      if (progress < 1) {
        requestAnimationFrame(step);
      } else {
        el.textContent = String(target);
      }
    };

    el.textContent = '0';
    requestAnimationFrame(step);
  };

  if ('IntersectionObserver' in window) {
    const observer = new IntersectionObserver(
      (entries, obs) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            animateCount(entry.target);
            obs.unobserve(entry.target);
          }
        });
      },
      { threshold: 0.3 }
    );
    counters.forEach((el) => observer.observe(el));
  } else {
    counters.forEach(animateCount);
  }
}

/**
 * Animates career match score bars on the results page using scaleX(0 -> 1).
 */
function initMatchScoreBars() {
  const bars = document.querySelectorAll('[data-score-bar]');
  if (!bars.length || prefersReducedMotion()) return;

  bars.forEach((bar) => bar.classList.add('is-collapsed'));

  const revealBar = (bar) => {
    requestAnimationFrame(() => {
      bar.classList.remove('is-collapsed');
    });
  };

  if ('IntersectionObserver' in window) {
    const observer = new IntersectionObserver(
      (entries, obs) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            revealBar(entry.target);
            obs.unobserve(entry.target);
          }
        });
      },
      { threshold: 0.2 }
    );
    bars.forEach((bar) => observer.observe(bar));
  } else {
    bars.forEach(revealBar);
  }
}

/**
 * Handles demo profile loading, live textarea character counters, and submit state.
 */
function initTranslateForm() {
  const sampleProfiles = {
    logistics: {
      experience_summary:
        'Served 6 years as a supply chain and logistics team lead coordinating inventory distribution, vendor schedules, and equipment readiness across multiple regional warehouses.',
      responsibilities:
        'Supervised a 14-person operations team, maintained 99% inventory accuracy across 3,000+ line items, streamlined receiving workflows, conducted safety and compliance audits, and trained new personnel on standard operating procedures.',
      identified_skills:
        'Inventory management, team supervision, supply chain coordination, SOP documentation, compliance auditing, problem solving',
      years_of_experience: '6',
      preferred_industry: 'Supply Chain & Logistics',
    },
    tech: {
      experience_summary:
        'Worked 5 years as a communications and network systems technician supporting enterprise hardware, troubleshooting connectivity issues, and maintaining uptime for distributed teams.',
      responsibilities:
        'Configured routers and switches, documented incident response steps, enforced cybersecurity hygiene and access controls, assisted non-technical staff with technical onboarding, and led preventive maintenance schedules.',
      identified_skills:
        'Network troubleshooting, hardware diagnostics, cybersecurity compliance, technical documentation, cross-team support',
      years_of_experience: '5',
      preferred_industry: 'Cybersecurity & IT Operations',
    },
    aviation: {
      experience_summary:
        'Spent 8 years as an aviation maintenance supervisor overseeing scheduled inspections, quality assurance checks, and cross-functional shift handoffs in high-reliability environments.',
      responsibilities:
        'Led daily maintenance briefings for 20 technicians, tracked parts procurement and regulatory inspection logs, enforced strict safety protocols, and mentored junior technicians to qualification milestones.',
      identified_skills:
        'Quality assurance, maintenance planning, safety compliance, team leadership, root cause analysis',
      years_of_experience: '8',
      preferred_industry: 'Aviation & Aerospace Maintenance',
    },
  };

  // Character counters for main textareas
  const updateCounter = (textarea, counterEl) => {
    const count = textarea.value.trim().length;
    const minLen = Number(counterEl.getAttribute('data-min-length')) || 20;
    counterEl.textContent = `${count} / ${minLen} min characters`;
    counterEl.classList.toggle('is-met', count >= minLen);
  };

  const counterPairs = [];
  document.querySelectorAll('[data-char-counter-for]').forEach((counterEl) => {
    const fieldId = counterEl.getAttribute('data-char-counter-for');
    const textarea = fieldId ? document.getElementById(fieldId) : null;
    if (!textarea) return;
    counterPairs.push([textarea, counterEl]);
    updateCounter(textarea, counterEl);
    textarea.addEventListener('input', () => updateCounter(textarea, counterEl));
  });

  // Demo profile buttons
  document.querySelectorAll('[data-sample-profile]').forEach((button) => {
    button.addEventListener('click', () => {
      const key = button.getAttribute('data-sample-profile');
      const profile = sampleProfiles[key];
      if (!profile) return;

      const fields = {
        id_experience_summary: profile.experience_summary,
        id_responsibilities: profile.responsibilities,
        id_identified_skills: profile.identified_skills,
        id_years_of_experience: profile.years_of_experience,
        id_preferred_industry: profile.preferred_industry,
      };

      Object.entries(fields).forEach(([id, value]) => {
        const el = document.getElementById(id);
        if (el) el.value = value;
      });

      counterPairs.forEach(([textarea, counterEl]) => updateCounter(textarea, counterEl));
    });
  });

  // Submit loading state ("Analyzing your experience...")
  const translateForm = document.getElementById('translate-form');
  const loadingOverlay = document.getElementById('loading-overlay');
  const submitStatus = document.getElementById('submit-status');
  const submitBtn = document.getElementById('submit-translate-btn');

  if (translateForm) {
    translateForm.addEventListener('submit', () => {
      if (!translateForm.checkValidity()) return;

      if (submitBtn) {
        submitBtn.disabled = true;
        submitBtn.textContent = 'Analyzing your experience...';
      }
      if (submitStatus) {
        submitStatus.classList.add('is-visible');
      }
      if (loadingOverlay) {
        loadingOverlay.classList.add('is-visible');
      }
    });
  }
}

/**
 * Copies resume bullet examples to clipboard with "Copied!" feedback.
 */
function initCopyButtons() {
  document.querySelectorAll('[data-copy-target]').forEach((button) => {
    button.addEventListener('click', async () => {
      const targetId = button.getAttribute('data-copy-target');
      const targetEl = targetId ? document.getElementById(targetId) : null;
      if (!targetEl) return;

      try {
        await navigator.clipboard.writeText(targetEl.textContent.trim());
        const original = button.textContent;
        button.textContent = 'Copied!';
        button.classList.add('is-copied');
        setTimeout(() => {
          button.textContent = original;
          button.classList.remove('is-copied');
        }, 1600);
      } catch {
        button.textContent = 'Copy manually';
      }
    });
  });
}
