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
        const vidFrame = modal.querySelector('[data-video-modal-frame]');
        if (vidFrame) vidFrame.setAttribute('src', 'about:blank');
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

  // Team Carousel: auto-moves left every 0.7s + manual Left/Right arrow controls
  document.querySelectorAll('[data-team-carousel]').forEach((carousel) => {
    const viewport = carousel.querySelector('[data-team-viewport]');
    const track = carousel.querySelector('[data-team-track]');
    const prevBtn = carousel.querySelector('[data-team-prev]');
    const nextBtn = carousel.querySelector('[data-team-next]');
    if (!viewport || !track) return;

    const originalCards = Array.from(track.children);
    const total = originalCards.length;
    if (total <= 1) return;

    // Clone items once for seamless infinite looping
    originalCards.forEach((card) => {
      const clone = card.cloneNode(true);
      clone.setAttribute('aria-hidden', 'true');
      clone.querySelectorAll('a, button').forEach((el) => el.setAttribute('tabindex', '-1'));
      track.appendChild(clone);
    });

    let index = 0;
    let isPaused = false;
    let timerId = null;

    const getStepWidth = () => {
      const first = track.children[0];
      const second = track.children[1];
      if (first && second) {
        const diff = second.offsetLeft - first.offsetLeft;
        if (diff > 0) return diff;
      }
      return (first ? first.offsetWidth : 310) + 20;
    };

    const setPosition = (targetIndex, animate = true) => {
      const step = getStepWidth();
      track.style.transition = animate ? 'transform 0.38s cubic-bezier(0.22, 1, 0.36, 1)' : 'none';
      track.style.transform = `translate3d(${-targetIndex * step}px, 0, 0)`;
      index = targetIndex;
    };

    const moveNext = () => {
      if (index >= total) {
        setPosition(0, false);
        void track.offsetWidth;
      }
      setPosition(index + 1, true);
    };

    const movePrev = () => {
      if (index <= 0) {
        setPosition(total, false);
        void track.offsetWidth;
      }
      setPosition(index - 1, true);
    };

    track.addEventListener('transitionend', () => {
      if (index >= total) {
        setPosition(0, false);
      }
    });

    const restartAutoplay = () => {
      if (timerId) clearInterval(timerId);
      if (prefersReducedMotion) return;
      timerId = setInterval(() => {
        if (!isPaused && !document.hidden) {
          moveNext();
        }
      }, 700);
    };

    prevBtn?.addEventListener('click', () => {
      movePrev();
      restartAutoplay();
    });

    nextBtn?.addEventListener('click', () => {
      moveNext();
      restartAutoplay();
    });

    carousel.addEventListener('mouseenter', () => {
      isPaused = true;
    });
    carousel.addEventListener('mouseleave', () => {
      isPaused = false;
    });
    carousel.addEventListener('focusin', () => {
      isPaused = true;
    });
    carousel.addEventListener('focusout', () => {
      isPaused = false;
    });

    window.addEventListener('resize', () => {
      setPosition(index % total, false);
    });

    setPosition(0, false);
    restartAutoplay();
  });

  // Video Demo Modal
  const videoModal = document.getElementById('videoModal');
  const videoModalTitle = videoModal?.querySelector('[data-video-modal-title]');
  const videoModalFrame = videoModal?.querySelector('[data-video-modal-frame]');
  const videoModalDrive = videoModal?.querySelector('[data-video-modal-drive]');

  function closeModalBackdrop(backdrop) {
    if (!backdrop) return;
    backdrop.hidden = true;
    const frame = backdrop.querySelector('[data-video-modal-frame]');
    if (frame) frame.setAttribute('src', 'about:blank');
  }

  document.querySelectorAll('[data-open-video]').forEach((btn) => {
    btn.addEventListener('click', () => {
      if (!videoModal) return;
      const title = btn.getAttribute('data-video-title') || 'Project Video Demo';
      const driveUrl = btn.getAttribute('data-video-url') || '#';
      const embedUrl = btn.getAttribute('data-video-embed') || driveUrl;
      if (videoModalTitle) videoModalTitle.textContent = title;
      if (videoModalFrame) videoModalFrame.setAttribute('src', embedUrl);
      if (videoModalDrive) videoModalDrive.setAttribute('href', driveUrl);
      videoModal.hidden = false;
    });
  });

  // Interactive Free Meeting Scheduler (Calendar + Day + Duration + Time -> CEO WhatsApp)
  document.querySelectorAll('[data-meeting-scheduler]').forEach((scheduler) => {
    const waNumber = scheduler.getAttribute('data-wa-number') || '447756393269';
    const ceoName = scheduler.getAttribute('data-ceo-name') || 'Shahzaib Nisar';
    const monthLabel = scheduler.querySelector('[data-cal-month]');
    const grid = scheduler.querySelector('[data-cal-grid]');
    const prevMonthBtn = scheduler.querySelector('[data-cal-prev]');
    const nextMonthBtn = scheduler.querySelector('[data-cal-next]');
    const dayLabel = scheduler.querySelector('[data-selected-day-label]');
    const durationBtns = Array.from(scheduler.querySelectorAll('[data-duration-btn]'));
    const slotBtns = Array.from(scheduler.querySelectorAll('[data-slot-btn]'));
    const bookingForm = scheduler.querySelector('[data-booking-form]');
    const statusEl = scheduler.querySelector('[data-booking-status]');
    const confirmBox = scheduler.querySelector('[data-booking-confirm]');

    if (!grid || !monthLabel || !bookingForm) return;

    const now = new Date();
    const today = new Date(now.getFullYear(), now.getMonth(), now.getDate());
    const defaultDate = new Date(today);
    if (defaultDate.getDay() === 0) defaultDate.setDate(defaultDate.getDate() + 1);
    else if (defaultDate.getDay() === 6) defaultDate.setDate(defaultDate.getDate() + 2);

    let selectedDate = defaultDate;
    let viewYear = selectedDate.getFullYear();
    let viewMonth = selectedDate.getMonth();
    let selectedDuration =
      durationBtns.find((b) => b.classList.contains('is-active'))?.getAttribute('data-duration-btn') ||
      '30 Minutes (Free)';
    let selectedSlot =
      slotBtns.find((b) => b.classList.contains('is-active'))?.getAttribute('data-slot-btn') ||
      '11:00 AM';

    const formatFullDate = (d) =>
      d.toLocaleDateString('en-GB', {
        weekday: 'long',
        day: 'numeric',
        month: 'long',
        year: 'numeric'
      });

    const updateSelectedDayBanner = () => {
      if (dayLabel) {
        dayLabel.textContent = `Selected Day & Date: ${formatFullDate(selectedDate)}`;
      }
    };

    const renderCalendar = () => {
      const monthStart = new Date(viewYear, viewMonth, 1);
      monthLabel.textContent = monthStart.toLocaleDateString('en-GB', {
        month: 'long',
        year: 'numeric'
      });

      const isCurrentMonth = viewYear === today.getFullYear() && viewMonth === today.getMonth();
      if (prevMonthBtn) prevMonthBtn.disabled = isCurrentMonth;

      grid.innerHTML = '';
      const startWeekday = (monthStart.getDay() + 6) % 7; // Monday = 0
      const daysInMonth = new Date(viewYear, viewMonth + 1, 0).getDate();

      for (let i = 0; i < startWeekday; i += 1) {
        const emptyCell = document.createElement('button');
        emptyCell.type = 'button';
        emptyCell.className = 'cal-day is-empty';
        emptyCell.disabled = true;
        emptyCell.tabIndex = -1;
        grid.appendChild(emptyCell);
      }

      for (let day = 1; day <= daysInMonth; day += 1) {
        const cellDate = new Date(viewYear, viewMonth, day);
        const btn = document.createElement('button');
        btn.type = 'button';
        btn.className = 'cal-day';
        btn.textContent = String(day);
        btn.setAttribute('aria-label', formatFullDate(cellDate));

        if (cellDate.getTime() === today.getTime()) btn.classList.add('is-today');
        if (cellDate.getTime() === selectedDate.getTime()) {
          btn.classList.add('is-selected');
          btn.setAttribute('aria-pressed', 'true');
        }

        if (cellDate < today) {
          btn.disabled = true;
        } else {
          btn.addEventListener('click', () => {
            selectedDate = cellDate;
            updateSelectedDayBanner();
            renderCalendar();
          });
        }
        grid.appendChild(btn);
      }
    };

    prevMonthBtn?.addEventListener('click', () => {
      if (viewYear === today.getFullYear() && viewMonth === today.getMonth()) return;
      viewMonth -= 1;
      if (viewMonth < 0) {
        viewMonth = 11;
        viewYear -= 1;
      }
      renderCalendar();
    });

    nextMonthBtn?.addEventListener('click', () => {
      viewMonth += 1;
      if (viewMonth > 11) {
        viewMonth = 0;
        viewYear += 1;
      }
      renderCalendar();
    });

    durationBtns.forEach((btn) => {
      btn.addEventListener('click', () => {
        selectedDuration = btn.getAttribute('data-duration-btn') || '30 Minutes (Free)';
        durationBtns.forEach((b) => b.classList.toggle('is-active', b === btn));
      });
    });

    slotBtns.forEach((btn) => {
      btn.addEventListener('click', () => {
        selectedSlot = btn.getAttribute('data-slot-btn') || '11:00 AM';
        slotBtns.forEach((b) => b.classList.toggle('is-active', b === btn));
      });
    });

    bookingForm.addEventListener('submit', (event) => {
      event.preventDefault();
      if (!bookingForm.reportValidity()) return;

      const formData = new FormData(bookingForm);
      const clientName = String(formData.get('client_name') || '').trim();
      const clientContact = String(formData.get('client_contact') || '').trim();
      const topic = String(formData.get('meeting_topic') || '').trim() || 'Free Consultation / Project Discussion';

      if (!clientName || !clientContact) {
        if (statusEl) {
          statusEl.textContent = 'Please enter your name and email or WhatsApp number.';
          statusEl.className = 'form-status is-error';
        }
        return;
      }

      const fullDateStr = formatFullDate(selectedDate);
      const waText = [
        `Hello ${ceoName} (CEO, Eluxo),`,
        '',
        'I would like to book a FREE consultation meeting:',
        `• Day & Date: ${fullDateStr}`,
        `• Time: ${selectedSlot} (UK GMT/BST)`,
        `• Duration: ${selectedDuration}`,
        `• Name: ${clientName}`,
        `• Contact: ${clientContact}`,
        `• Topic: ${topic}`
      ].join('\n');

      const waUrl = `https://wa.me/${waNumber}?text=${encodeURIComponent(waText)}`;
      window.open(waUrl, '_blank', 'noopener,noreferrer');

      if (statusEl) {
        statusEl.textContent = 'Opening WhatsApp to send your free meeting booking to CEO Shahzaib Nisar.';
        statusEl.className = 'form-status is-success';
      }
      if (confirmBox) {
        confirmBox.innerHTML = `
          <div><strong>Meeting Ready to Confirm via WhatsApp</strong><br>${fullDateStr} at ${selectedSlot} (${selectedDuration})</div>
          <a class="button button-primary" href="${waUrl}" target="_blank" rel="noopener noreferrer">Send Booking to CEO on WhatsApp ↗</a>
        `;
        confirmBox.hidden = false;
      }
    });

    updateSelectedDayBanner();
    renderCalendar();
  });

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
      if (event.target === backdrop) closeModalBackdrop(backdrop);
    });
    backdrop.querySelectorAll('[data-modal-close]').forEach((closeBtn) => {
      closeBtn.addEventListener('click', () => {
        closeModalBackdrop(backdrop);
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
            `Name: ${payload.name || ''}\nEmail: ${payload.email || ''}\nCompany: ${payload.company || 'Not provided'}\nService / Role: ${payload.service || payload.role || 'General'}\nScale: ${payload.budget || 'N/A'}\n\nMessage:\n${payload.message || ''}`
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
