(() => {
  const prefersReducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const CONTACT_EMAIL = 'shahzaibnisar23@gmail.com';
  const CONSENT_KEY = 'eluxo_cookie_consent_v1';

  // Footer year
  const yearEl = document.getElementById('year');
  if (yearEl) yearEl.textContent = String(new Date().getFullYear());

  // Mobile navigation drawer
  const menuButton = document.querySelector('.menu-toggle');
  const nav = document.querySelector('.nav');

  function setMenuOpen(open) {
    if (!nav || !menuButton) return;
    nav.classList.toggle('open', open);
    menuButton.setAttribute('aria-expanded', String(open));
    menuButton.setAttribute('aria-label', open ? 'Close navigation menu' : 'Open navigation menu');
  }

  menuButton?.addEventListener('click', () => {
    setMenuOpen(!nav.classList.contains('open'));
  });

  nav?.querySelectorAll('a').forEach((link) => {
    link.addEventListener('click', () => setMenuOpen(false));
  });

  // Services dropdown
  const dropdown = document.querySelector('.nav-dropdown');
  const dropdownTrigger = dropdown?.querySelector('.nav-dropdown-trigger');

  function setDropdownOpen(open) {
    if (!dropdown || !dropdownTrigger) return;
    dropdown.classList.toggle('is-open', open);
    dropdownTrigger.setAttribute('aria-expanded', String(open));
  }

  dropdownTrigger?.addEventListener('click', (event) => {
    event.stopPropagation();
    setDropdownOpen(!dropdown.classList.contains('is-open'));
  });

  document.addEventListener('click', (event) => {
    if (dropdown && !dropdown.contains(event.target)) {
      setDropdownOpen(false);
    }
    if (nav?.classList.contains('open') && !nav.contains(event.target) && !menuButton?.contains(event.target)) {
      setMenuOpen(false);
    }
  });

  document.addEventListener('keydown', (event) => {
    if (event.key === 'Escape') {
      if (dropdown?.classList.contains('is-open')) {
        setDropdownOpen(false);
        dropdownTrigger?.focus();
      }
      if (nav?.classList.contains('open')) {
        setMenuOpen(false);
        menuButton?.focus();
      }
      document.querySelectorAll('.modal-backdrop:not([hidden])').forEach((modal) => {
        modal.hidden = true;
      });
    }
  });

  // Active navigation link highlighting
  const currentPath = window.location.pathname.replace(/index\.html$/, '') || '/';
  document.querySelectorAll('.nav a[href]').forEach((link) => {
    const href = link.getAttribute('href');
    if (!href || href.startsWith('#')) return;
    const normalized = href.replace(/index\.html$/, '');
    const isExactHome = normalized === '/' && currentPath === '/';
    const isSectionMatch = normalized !== '/' && currentPath.startsWith(normalized);
    if (isExactHome || isSectionMatch) {
      link.classList.add('is-active');
      link.setAttribute('aria-current', 'page');
      if (link.closest('.nav-dropdown-panel')) {
        dropdownTrigger?.classList.add('is-active');
      }
    }
  });

  // Back to top button
  const topButton = document.querySelector('.fab-top');
  if (topButton) {
    const toggleTopBtn = () => {
      topButton.classList.toggle('is-visible', window.scrollY > 360);
    };
    window.addEventListener('scroll', toggleTopBtn, { passive: true });
    toggleTopBtn();
    topButton.addEventListener('click', () => {
      window.scrollTo({
        top: 0,
        behavior: prefersReducedMotion ? 'auto' : 'smooth'
      });
    });
  }

  // Reusable GSAP + ScrollTrigger Motion System (fail-safe: content never stays hidden)
  function initScrollProgressFallback() {
    const bar = document.getElementById('scrollProgress');
    if (!bar) return;
    const update = () => {
      const docHeight = document.documentElement.scrollHeight - window.innerHeight;
      const ratio = docHeight > 0 ? Math.min(1, Math.max(0, window.scrollY / docHeight)) : 0;
      bar.style.transform = `scaleX(${ratio})`;
    };
    window.addEventListener('scroll', update, { passive: true });
    window.addEventListener('resize', update, { passive: true });
    update();
  }

  function restoreVisibilitySafety() {
    document.querySelectorAll('[data-animate], [data-stagger-item], .reveal').forEach((el) => {
      const rect = el.getBoundingClientRect();
      if (rect.top < window.innerHeight * 1.15) {
        el.style.opacity = '1';
        el.style.transform = 'none';
      }
    });
  }

  function initMotionSystem() {
    const progressBar = document.getElementById('scrollProgress');
    if (prefersReducedMotion) return;

    const hasGsap = typeof window.gsap !== 'undefined' && typeof window.ScrollTrigger !== 'undefined';
    if (!hasGsap) {
      initScrollProgressFallback();
      return;
    }

    try {
      const { gsap, ScrollTrigger } = window;
      gsap.registerPlugin(ScrollTrigger);

      // 1. Scroll progress bar
      if (progressBar) {
        gsap.to(progressBar, {
          scaleX: 1,
          ease: 'none',
          scrollTrigger: {
            trigger: document.documentElement,
            start: 'top top',
            end: 'bottom bottom',
            scrub: 0.15
          }
        });
      }

      // 2. Hero above-the-fold staggered entrance + floating subtle parallax
      const heroCopy = document.querySelector('.hero-copy, .page-hero [data-animate]');
      if (heroCopy) {
        const heroChildren = heroCopy.querySelectorAll('.eyebrow, h1, .hero-lead, .page-hero-lead, .hero-actions, .page-hero-actions, .hero-note');
        if (heroChildren.length) {
          gsap.from(heroChildren, {
            opacity: 0,
            y: 22,
            duration: 0.65,
            stagger: 0.08,
            ease: 'power3.out',
            clearProps: 'opacity,transform'
          });
        }
      }

      const mm = gsap.matchMedia();
      mm.add('(min-width: 769px)', () => {
        document.querySelectorAll('[data-parallax]').forEach((el) => {
          const speed = Number(el.getAttribute('data-parallax')) || 10;
          gsap.to(el, {
            yPercent: speed,
            ease: 'none',
            scrollTrigger: {
              trigger: el.closest('section') || el,
              start: 'top top',
              end: 'bottom top',
              scrub: true
            }
          });
        });

        // Subtle continuous float on hero floating cards
        document.querySelectorAll('.float-card').forEach((card, idx) => {
          gsap.to(card, {
            y: idx % 2 === 0 ? -7 : 7,
            duration: 2.6 + idx * 0.4,
            repeat: -1,
            yoyo: true,
            ease: 'sine.inOut'
          });
        });
      });

      // 3. Fade, slide and scale reveals
      document.querySelectorAll('[data-animate]').forEach((el) => {
        if (el.closest('.hero') || el.closest('.page-hero')) return;
        const type = el.getAttribute('data-animate') || 'fade-up';
        const fromVars = { opacity: 0, duration: 0.65, ease: 'power3.out', clearProps: 'opacity,transform' };
        if (type === 'fade-up') fromVars.y = 24;
        else if (type === 'slide-left') fromVars.x = -26;
        else if (type === 'slide-right') fromVars.x = 26;
        else if (type === 'scale-in') fromVars.scale = 0.94;

        gsap.from(el, {
          ...fromVars,
          scrollTrigger: {
            trigger: el,
            start: 'top 90%',
            once: true
          }
        });
      });

      // 4. Staggered card grids
      document.querySelectorAll('[data-stagger]').forEach((grid) => {
        const items = grid.querySelectorAll('[data-stagger-item]');
        if (!items.length) return;
        gsap.from(items, {
          opacity: 0,
          y: 22,
          scale: 0.98,
          duration: 0.55,
          stagger: 0.08,
          ease: 'power2.out',
          clearProps: 'opacity,transform',
          scrollTrigger: {
            trigger: grid,
            start: 'top 88%',
            once: true
          }
        });
      });

      // 5. Animated counters for factual milestones
      document.querySelectorAll('[data-counter]').forEach((el) => {
        const target = Number(el.getAttribute('data-target'));
        if (!Number.isFinite(target)) return;
        const prefix = el.getAttribute('data-prefix') || '';
        const suffix = el.getAttribute('data-suffix') || '';
        const noFormat = el.getAttribute('data-no-format') === 'true';
        const state = { val: 0 };

        gsap.to(state, {
          val: target,
          duration: 1.15,
          ease: 'power2.out',
          scrollTrigger: {
            trigger: el,
            start: 'top 90%',
            once: true
          },
          onUpdate: () => {
            const rounded = Math.round(state.val);
            const display = noFormat ? String(rounded) : rounded.toLocaleString('en-GB');
            el.textContent = `${prefix}${display}${suffix}`;
          },
          onComplete: () => {
            const display = noFormat ? String(target) : target.toLocaleString('en-GB');
            el.textContent = `${prefix}${display}${suffix}`;
          }
        });
      });

      // 6. Process timeline line + step animation
      document.querySelectorAll('[data-timeline]').forEach((timeline) => {
        const fill = timeline.querySelector('[data-timeline-line]');
        const steps = timeline.querySelectorAll('[data-timeline-step]');

        if (fill) {
          gsap.from(fill, {
            scaleY: 0,
            ease: 'none',
            scrollTrigger: {
              trigger: timeline,
              start: 'top 80%',
              end: 'bottom 70%',
              scrub: 0.25
            }
          });
        }

        if (steps.length) {
          gsap.from(steps, {
            opacity: 0,
            x: -18,
            duration: 0.55,
            stagger: 0.12,
            ease: 'power2.out',
            clearProps: 'opacity,transform',
            scrollTrigger: {
              trigger: timeline,
              start: 'top 85%',
              once: true
            }
          });
        }
      });

      // 7. Scroll-linked horizontal Team glide (scroll down -> moves left; scroll up -> reverses right)
      document.querySelectorAll('[data-team-scroll]').forEach((viewport) => {
        const track = viewport.querySelector('[data-team-track]');
        if (!track) return;
        viewport.style.overflow = 'hidden';

        gsap.fromTo(
          track,
          { x: 0 },
          {
            x: () => -Math.max(0, track.scrollWidth - viewport.clientWidth),
            ease: 'none',
            scrollTrigger: {
              trigger: viewport.closest('section') || viewport,
              start: 'top 78%',
              end: 'bottom 22%',
              scrub: 0.75,
              invalidateOnRefresh: true
            }
          }
        );
      });

      // Fail-safe check after layout settles
      window.addEventListener('load', () => {
        ScrollTrigger.refresh();
        restoreVisibilitySafety();
      });
      setTimeout(restoreVisibilitySafety, 1800);
    } catch {
      document.querySelectorAll('[data-animate], [data-stagger-item], [data-timeline-step]').forEach((el) => {
        el.style.opacity = '1';
        el.style.transform = 'none';
      });
      initScrollProgressFallback();
    }
  }

  initMotionSystem();

  // Portfolio category filter
  const filterBtns = document.querySelectorAll('[data-filter-btn]');
  const projectCards = document.querySelectorAll('[data-project-card]');
  if (filterBtns.length && projectCards.length) {
    filterBtns.forEach((btn) => {
      btn.addEventListener('click', () => {
        const selected = btn.getAttribute('data-filter-btn') || 'all';
        filterBtns.forEach((b) => {
          const active = b === btn;
          b.classList.toggle('is-active', active);
          b.setAttribute('aria-pressed', String(active));
        });
        projectCards.forEach((card) => {
          const category = card.getAttribute('data-category') || '';
          const show = selected === 'all' || category === selected;
          card.hidden = !show;
        });
      });
    });
  }

  // Multi-step Quote Wizard
  const wizard = document.querySelector('[data-quote-wizard]');
  if (wizard) {
    const panels = Array.from(wizard.querySelectorAll('[data-wizard-panel]'));
    const stepPills = Array.from(wizard.querySelectorAll('[data-wizard-pill]'));
    const pkgParam = new URLSearchParams(window.location.search).get('package');
    if (pkgParam) {
      const pkgSelect = wizard.querySelector('select[name="package_tier"]');
      if (pkgSelect) {
        const match = Array.from(pkgSelect.options).find((opt) =>
          opt.value.toLowerCase().includes(pkgParam.toLowerCase())
        );
        if (match) pkgSelect.value = match.value;
      }
    }
    let currentStep = 0;

    const showStep = (idx) => {
      currentStep = Math.max(0, Math.min(panels.length - 1, idx));
      panels.forEach((panel, i) => {
        panel.hidden = i !== currentStep;
      });
      stepPills.forEach((pill, i) => {
        pill.classList.toggle('is-active', i === currentStep);
        pill.classList.toggle('is-complete', i < currentStep);
      });
    };

    wizard.querySelectorAll('[data-wizard-next]').forEach((btn) => {
      btn.addEventListener('click', () => {
        const currentPanel = panels[currentStep];
        const fields = currentPanel.querySelectorAll('input, select, textarea');
        for (const field of fields) {
          if (!field.reportValidity()) return;
        }
        showStep(currentStep + 1);
      });
    });

    wizard.querySelectorAll('[data-wizard-prev]').forEach((btn) => {
      btn.addEventListener('click', () => showStep(currentStep - 1));
    });

    showStep(0);
  }

  // Cookie Consent Manager (strictly blocks optional scripts before consent)
  const cookieBanner = document.getElementById('cookieBanner');
  const cookieModal = document.getElementById('cookieModal');
  const analyticsToggle = document.getElementById('consentAnalytics');
  const marketingToggle = document.getElementById('consentMarketing');

  function readConsent() {
    try {
      const raw = localStorage.getItem(CONSENT_KEY);
      return raw ? JSON.parse(raw) : null;
    } catch {
      return null;
    }
  }

  function applyConsent(consent) {
    window.EluxoConsent = consent;
    if (analyticsToggle) analyticsToggle.checked = Boolean(consent.analytics);
    if (marketingToggle) marketingToggle.checked = Boolean(consent.marketing);
    window.dispatchEvent(new CustomEvent('eluxo:consent-updated', { detail: consent }));
  }

  function saveConsent(analytics, marketing) {
    const consent = {
      necessary: true,
      analytics: Boolean(analytics),
      marketing: Boolean(marketing),
      updatedAt: new Date().toISOString()
    };
    try {
      localStorage.setItem(CONSENT_KEY, JSON.stringify(consent));
    } catch {
      // Ignore storage failures in restricted browsing modes
    }
    applyConsent(consent);
    if (cookieBanner) cookieBanner.hidden = true;
    if (cookieModal) cookieModal.hidden = true;
  }

  const existingConsent = readConsent();
  if (existingConsent) {
    applyConsent(existingConsent);
  } else {
    window.EluxoConsent = { necessary: true, analytics: false, marketing: false };
    if (cookieBanner) cookieBanner.hidden = false;
  }

  document.querySelectorAll('[data-cookie-accept]').forEach((btn) => {
    btn.addEventListener('click', () => saveConsent(true, true));
  });

  document.querySelectorAll('[data-cookie-reject]').forEach((btn) => {
    btn.addEventListener('click', () => saveConsent(false, false));
  });

  document.querySelectorAll('[data-cookie-manage]').forEach((btn) => {
    btn.addEventListener('click', () => {
      const current = readConsent() || { analytics: false, marketing: false };
      if (analyticsToggle) analyticsToggle.checked = Boolean(current.analytics);
      if (marketingToggle) marketingToggle.checked = Boolean(current.marketing);
      if (cookieModal) cookieModal.hidden = false;
    });
  });

  document.getElementById('saveCookiePrefs')?.addEventListener('click', () => {
    saveConsent(analyticsToggle?.checked, marketingToggle?.checked);
  });

  // Consultation booking modal
  const bookingModal = document.getElementById('bookingModal');
  document.querySelectorAll('[data-open-booking]').forEach((btn) => {
    btn.addEventListener('click', (event) => {
      const url = btn.getAttribute('data-booking-url');
      const configured = btn.getAttribute('data-booking-configured') === 'true';
      if (configured && url) return;
      event.preventDefault();
      if (bookingModal) bookingModal.hidden = false;
    });
  });

  // Modal close buttons & backdrop clicks
  document.querySelectorAll('.modal-backdrop').forEach((backdrop) => {
    backdrop.addEventListener('click', (event) => {
      if (event.target === backdrop) backdrop.hidden = true;
    });
    backdrop.querySelectorAll('[data-modal-close]').forEach((closeBtn) => {
      closeBtn.addEventListener('click', () => {
        backdrop.hidden = true;
      });
    });
  });

  // Unified form handler (Contact, Quote, Careers, Newsletter -> /api/contact)
  document.querySelectorAll('form[data-eluxo-form]').forEach((form) => {
    const loadedAt = Date.now();
    const statusEl = form.querySelector('.form-status');
    const submitBtn = form.querySelector('[type="submit"]');
    const defaultBtnHtml = submitBtn ? submitBtn.innerHTML : '';

    form.addEventListener('submit', async (event) => {
      event.preventDefault();
      if (!form.reportValidity()) return;

      const formData = new FormData(form);
      if (formData.get('website_url')) {
        if (statusEl) {
          statusEl.textContent = 'Thank you. Your submission has been received.';
          statusEl.className = 'form-status is-success';
        }
        return;
      }

      const nowMs = Date.now();
      if (nowMs - loadedAt < 1000) {
        if (statusEl) {
          statusEl.textContent = 'Please wait a moment before submitting.';
          statusEl.className = 'form-status is-error';
        }
        return;
      }

      const payload = Object.fromEntries(formData.entries());
      payload.formType = form.dataset.eluxoForm || 'contact';
      payload._loadedAt = loadedAt;
      payload._submittedAtMs = nowMs;
      payload.pageUrl = window.location.href;

      if (submitBtn) {
        submitBtn.disabled = true;
        submitBtn.textContent = 'Sending...';
      }
      if (statusEl) {
        statusEl.textContent = '';
        statusEl.className = 'form-status';
      }

      const endpoint = form.getAttribute('action') || '/api/contact';
      try {
        const res = await fetch(endpoint, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(payload)
        });
        const data = await res.json().catch(() => ({}));
        if (!res.ok) {
          throw new Error(data.error || 'Unable to send right now. Please try again.');
        }
        if (statusEl) {
          statusEl.textContent = data.message || 'Thank you — we have received your message and will reply shortly.';
          statusEl.className = 'form-status is-success';
        }
        form.reset();
        if (form.dataset.redirectThankYou === 'true') {
          window.location.href = '/thank-you/';
        }
      } catch (err) {
        const isNewsletter = payload.formType === 'newsletter';
        if (isNewsletter) {
          if (statusEl) {
            statusEl.textContent = `${err.message} You can also email ${CONTACT_EMAIL}.`;
            statusEl.className = 'form-status is-error';
          }
        } else {
          const subject = encodeURIComponent(`New ${payload.formType} enquiry — ${payload.service || payload.role || 'Eluxo'}`);
          const body = encodeURIComponent(
            `Name: ${payload.name || ''}\nEmail: ${payload.email || ''}\nCompany: ${payload.company || 'Not provided'}\nService / Role: ${payload.service || payload.role || 'General'}\nPackage: ${payload.package_tier || 'N/A'}\n\nMessage:\n${payload.message || ''}`
          );
          if (statusEl) {
            statusEl.innerHTML = `${err.message} <a href="mailto:${CONTACT_EMAIL}?subject=${subject}&body=${body}" style="text-decoration:underline;color:#4d7c0f;">Send via email app</a> or message us on WhatsApp.`;
            statusEl.className = 'form-status is-error';
          }
        }
      } finally {
        if (submitBtn) {
          submitBtn.disabled = false;
          submitBtn.innerHTML = defaultBtnHtml;
        }
      }
    });
  });
})();
