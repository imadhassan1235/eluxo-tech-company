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
    const isOpen = !nav.classList.contains('open');
    setMenuOpen(isOpen);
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

  // Subtle scroll reveal
  const revealItems = document.querySelectorAll('.reveal');
  if (revealItems.length > 0) {
    if (prefersReducedMotion || !('IntersectionObserver' in window)) {
      revealItems.forEach((el) => el.classList.add('is-visible'));
    } else {
      const observer = new IntersectionObserver(
        (entries) => {
          entries.forEach((entry) => {
            if (entry.isIntersecting) {
              entry.target.classList.add('is-visible');
              observer.unobserve(entry.target);
            }
          });
        },
        { threshold: 0.12, rootMargin: '0px 0px -32px 0px' }
      );
      revealItems.forEach((el) => observer.observe(el));
    }
  }

  // Cookie Consent Manager (strictly blocks analytics/marketing before consent)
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
      if (configured && url) {
        return; // Allow normal external navigation when real URL is configured
      }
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

  // Unified form handler (Contact, Newsletter, etc.)
  document.querySelectorAll('form[data-eluxo-form]').forEach((form) => {
    const loadedAt = Date.now();
    const statusEl = form.querySelector('.form-status');
    const submitBtn = form.querySelector('[type="submit"]');
    const defaultBtnHtml = submitBtn ? submitBtn.innerHTML : '';

    form.addEventListener('submit', async (event) => {
      event.preventDefault();
      if (!form.reportValidity()) return;

      const formData = new FormData(form);
      // Honeypot & speed spam check
      if (formData.get('website_url')) {
        if (statusEl) {
          statusEl.textContent = 'Thank you. Your submission has been received.';
          statusEl.className = 'form-status is-success';
        }
        return;
      }

      if (Date.now() - loadedAt < 1200) {
        if (statusEl) {
          statusEl.textContent = 'Please wait a moment before submitting.';
          statusEl.className = 'form-status is-error';
        }
        return;
      }

      const payload = Object.fromEntries(formData.entries());
      payload._submittedAt = new Date().toISOString();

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
        const isNewsletter = form.dataset.eluxoForm === 'newsletter';
        if (isNewsletter) {
          if (statusEl) {
            statusEl.textContent = `Newsletter endpoint is not connected on this static preview. Email ${CONTACT_EMAIL} to join updates.`;
            statusEl.className = 'form-status is-error';
          }
        } else {
          const subject = encodeURIComponent(`New enquiry — ${payload.service || 'Eluxo Website'}`);
          const body = encodeURIComponent(
            `Name: ${payload.name || ''}\nEmail: ${payload.email || ''}\nCompany: ${payload.company || 'Not provided'}\nService: ${payload.service || 'General'}\n\nMessage:\n${payload.message || ''}`
          );
          if (statusEl) {
            statusEl.innerHTML = `Could not reach form API (${err.message}). <a href="mailto:${CONTACT_EMAIL}?subject=${subject}&body=${body}" style="text-decoration:underline;color:#4d7c0f;">Send directly via your email app</a> or message us on WhatsApp.`;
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
