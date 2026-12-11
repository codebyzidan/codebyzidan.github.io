(() => {
  'use strict';

  // Mobile navigation
  const menuToggle = document.querySelector('.menu-toggle');
  const navLinks = document.querySelector('.nav-links');
  if (menuToggle && navLinks) {
    const closeMenu = () => {
      menuToggle.setAttribute('aria-expanded', 'false');
      navLinks.classList.remove('open');
    };

    menuToggle.addEventListener('click', () => {
      const expanded = menuToggle.getAttribute('aria-expanded') === 'true';
      menuToggle.setAttribute('aria-expanded', String(!expanded));
      navLinks.classList.toggle('open', !expanded);
    });

    navLinks.querySelectorAll('a').forEach(link => {
      link.addEventListener('click', closeMenu);
    });

    document.addEventListener('keydown', event => {
      if (event.key === 'Escape' && navLinks.classList.contains('open')) {
        closeMenu();
        menuToggle.focus();
      }
    });
  }

  const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const header = document.querySelector('.site-header');
  const progressBar = document.querySelector('.scroll-progress span');
  const hero = document.querySelector('.hero');
  const heroVisual = document.querySelector('.hero-visual');
  const systemCard = document.querySelector('.system-card');

  // Reveal content with a slight stagger as sections enter the viewport.
  const revealItems = document.querySelectorAll('.reveal');
  if ('IntersectionObserver' in window && !reduceMotion) {
    const revealObserver = new IntersectionObserver((entries, observer) => {
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          entry.target.classList.add('visible');
          observer.unobserve(entry.target);
        }
      });
    }, { threshold: 0.12, rootMargin: '0px 0px -4% 0px' });
    revealItems.forEach(item => revealObserver.observe(item));
  } else {
    revealItems.forEach(item => item.classList.add('visible'));
  }

  // Scroll progress, compact header state, and restrained hero depth movement.
  let scrollTicking = false;
  const updateScrollEffects = () => {
    const scrollable = document.documentElement.scrollHeight - window.innerHeight;
    const progress = scrollable > 0 ? Math.min(window.scrollY / scrollable, 1) : 0;
    if (progressBar) {
      progressBar.style.transform = `scaleX(${progress})`;
    }
    if (header) {
      header.classList.toggle('is-scrolled', window.scrollY > 12);
    }

    if (hero && !reduceMotion && window.innerWidth > 700) {
      const heroShift = -Math.min(window.scrollY, hero.offsetHeight) * 0.045;
      document.documentElement.style.setProperty('--hero-scroll-shift', `${heroShift}px`);
      document.documentElement.style.setProperty('--hero-copy-shift', `${heroShift * 0.52}px`);
    }
    scrollTicking = false;
  };
  window.addEventListener('scroll', () => {
    if (!scrollTicking) {
      window.requestAnimationFrame(updateScrollEffects);
      scrollTicking = true;
    }
  }, { passive: true });
  window.addEventListener('resize', updateScrollEffects, { passive: true });
  updateScrollEffects();

  // Pointer-responsive hero spotlight and a very subtle dashboard tilt.
  if (
    hero &&
    heroVisual &&
    systemCard &&
    !reduceMotion &&
    window.matchMedia('(hover: hover) and (pointer: fine)').matches &&
    window.innerWidth > 700
  ) {
    hero.addEventListener('pointermove', event => {
      if (event.pointerType !== 'mouse') return;
      const bounds = hero.getBoundingClientRect();
      const x = (event.clientX - bounds.left) / bounds.width;
      const y = (event.clientY - bounds.top) / bounds.height;
      hero.style.setProperty('--spot-x', `${(x * 100).toFixed(1)}%`);
      hero.style.setProperty('--spot-y', `${(y * 100).toFixed(1)}%`);
      heroVisual.style.setProperty('--hero-move-x', `${((x - 0.5) * 13).toFixed(1)}px`);
      heroVisual.style.setProperty('--hero-move-y', `${((y - 0.5) * 10).toFixed(1)}px`);

      if (event.target.closest('.system-card')) {
        const cardBounds = systemCard.getBoundingClientRect();
        const cardX = (event.clientX - cardBounds.left) / cardBounds.width - 0.5;
        const cardY = (event.clientY - cardBounds.top) / cardBounds.height - 0.5;
        systemCard.style.setProperty('--tilt-x', `${(-cardY * 2.4).toFixed(2)}deg`);
        systemCard.style.setProperty('--tilt-y', `${(cardX * 3.2).toFixed(2)}deg`);
      } else {
        systemCard.style.setProperty('--tilt-x', '0deg');
        systemCard.style.setProperty('--tilt-y', '0deg');
      }
    });

    hero.addEventListener('pointerleave', () => {
      hero.style.setProperty('--spot-x', '78%');
      hero.style.setProperty('--spot-y', '48%');
      heroVisual.style.setProperty('--hero-move-x', '0px');
      heroVisual.style.setProperty('--hero-move-y', '0px');
      systemCard.style.setProperty('--tilt-x', '0deg');
      systemCard.style.setProperty('--tilt-y', '0deg');
    });
  }

  // Cycle the highlighted step in the hero workflow illustration.
  const flowSteps = [...document.querySelectorAll('.flow-step')];
  if (flowSteps.length && !reduceMotion) {
    let activeFlow = 1;
    window.setInterval(() => {
      if (document.hidden) return;
      flowSteps[activeFlow].classList.remove('active');
      activeFlow = (activeFlow + 1) % flowSteps.length;
      flowSteps[activeFlow].classList.add('active');
    }, 2600);
  }

  // Highlight the navigation item for the section currently in view (on landing page).
  if (navLinks && 'IntersectionObserver' in window) {
    const sectionLinks = [...navLinks.querySelectorAll('a[data-section-link]')].filter(link => {
      if (!link.hash || link.hash === '#beranda') return false;
      return Boolean(document.querySelector(link.hash));
    });

    if (sectionLinks.length) {
      const observedSections = sectionLinks
        .map(link => document.querySelector(link.hash))
        .filter(Boolean);
      const heroSection = document.querySelector('#beranda');
      if (heroSection) observedSections.push(heroSection);

      const sectionObserver = new IntersectionObserver(entries => {
        entries.forEach(entry => {
          if (!entry.isIntersecting) return;
          const activeHash = `#${entry.target.id}`;
          sectionLinks.forEach(link => {
            link.classList.toggle('is-active', link.hash === activeHash);
          });
        });
      }, { rootMargin: '-30% 0px -55% 0px', threshold: 0 });

      observedSections.forEach(section => sectionObserver.observe(section));
    }
  }

  // Accessible FAQ accordion.
  document.querySelectorAll('.faq-question').forEach(button => {
    button.addEventListener('click', () => {
      const item = button.closest('.faq-item');
      if (!item) return;
      const isOpen = item.classList.contains('open');
      document.querySelectorAll('.faq-item').forEach(row => {
        row.classList.remove('open');
        const qBtn = row.querySelector('.faq-question');
        if (qBtn) qBtn.setAttribute('aria-expanded', 'false');
      });
      if (!isOpen) {
        item.classList.add('open');
        button.setAttribute('aria-expanded', 'true');
      }
    });
  });

  // Fallback notice if WhatsApp number has not been configured yet.
  document.querySelectorAll('[data-wa-configured="false"]').forEach(link => {
    link.addEventListener('click', event => {
      if (link.classList.contains('whatsapp-float') && link.dataset.justDragged === 'true') {
        event.preventDefault();
        return;
      }
      event.preventDefault();
      window.alert('Nomor WhatsApp Zids.id belum diatur. Silakan atur melalui Dashboard Admin.');
    });
  });

  // Make the round WhatsApp shortcut draggable with mouse, pen, or touch.
  const whatsappWidget = document.querySelector('.whatsapp-float');
  if (whatsappWidget) {
    let drag = null;
    let suppressClick = false;
    const clamp = (value, min, max) => Math.min(Math.max(value, min), max);

    whatsappWidget.addEventListener('pointerdown', event => {
      if (event.button !== 0 && event.pointerType === 'mouse') return;
      const rect = whatsappWidget.getBoundingClientRect();
      drag = {
        pointerId: event.pointerId,
        startX: event.clientX,
        startY: event.clientY,
        offsetX: event.clientX - rect.left,
        offsetY: event.clientY - rect.top,
        moved: false,
      };
      whatsappWidget.setPointerCapture(event.pointerId);
    });

    whatsappWidget.addEventListener('pointermove', event => {
      if (!drag || event.pointerId !== drag.pointerId) return;
      const dx = event.clientX - drag.startX;
      const dy = event.clientY - drag.startY;
      if (!drag.moved && Math.hypot(dx, dy) > 5) {
        drag.moved = true;
        whatsappWidget.classList.add('is-dragging');
      }
      if (!drag.moved) return;
      const maxX = window.innerWidth - whatsappWidget.offsetWidth - 8;
      const maxY = window.innerHeight - whatsappWidget.offsetHeight - 8;
      whatsappWidget.style.left = `${clamp(event.clientX - drag.offsetX, 8, maxX)}px`;
      whatsappWidget.style.top = `${clamp(event.clientY - drag.offsetY, 8, maxY)}px`;
      whatsappWidget.style.right = 'auto';
      whatsappWidget.style.bottom = 'auto';
    });

    const finishDrag = event => {
      if (!drag || event.pointerId !== drag.pointerId) return;
      if (drag.moved) {
        suppressClick = true;
        whatsappWidget.dataset.justDragged = 'true';
        whatsappWidget.classList.remove('is-dragging');
        window.setTimeout(() => {
          suppressClick = false;
          delete whatsappWidget.dataset.justDragged;
        }, 0);
      }
      drag = null;
    };

    whatsappWidget.addEventListener('pointerup', finishDrag);
    whatsappWidget.addEventListener('pointercancel', finishDrag);
    whatsappWidget.addEventListener('click', event => {
      if (suppressClick) {
        event.preventDefault();
        event.stopPropagation();
      }
    });

    window.addEventListener('resize', () => {
      if (whatsappWidget.style.left && whatsappWidget.style.top) {
        const rect = whatsappWidget.getBoundingClientRect();
        whatsappWidget.style.left = `${clamp(rect.left, 8, window.innerWidth - rect.width - 8)}px`;
        whatsappWidget.style.top = `${clamp(rect.top, 8, window.innerHeight - rect.height - 8)}px`;
      }
    }, { passive: true });
  }

  // Accessible gallery lightbox modal on portfolio detail page.
  const lightboxModal = document.getElementById('lightbox-modal');
  const lightboxTriggers = [...document.querySelectorAll('[data-lightbox-src]')];
  if (lightboxModal && lightboxTriggers.length) {
    const imgEl = lightboxModal.querySelector('[data-lightbox-img]');
    const captionEl = lightboxModal.querySelector('[data-lightbox-caption-el]');
    const closeEls = lightboxModal.querySelectorAll('[data-lightbox-close]');
    const prevBtn = lightboxModal.querySelector('[data-lightbox-prev]');
    const nextBtn = lightboxModal.querySelector('[data-lightbox-next]');
    let activeIndex = 0;
    let lastFocused = null;

    const showSlide = index => {
      activeIndex = (index + lightboxTriggers.length) % lightboxTriggers.length;
      const trigger = lightboxTriggers[activeIndex];
      const src = trigger.dataset.lightboxSrc || '';
      const caption = trigger.dataset.lightboxCaption || '';
      if (imgEl) {
        imgEl.src = src;
        imgEl.alt = caption;
      }
      if (captionEl) {
        captionEl.textContent = caption;
        captionEl.hidden = !caption;
      }
      const multiple = lightboxTriggers.length > 1;
      if (prevBtn) prevBtn.hidden = !multiple;
      if (nextBtn) nextBtn.hidden = !multiple;
    };

    const openLightbox = index => {
      lastFocused = document.activeElement;
      showSlide(index);
      lightboxModal.hidden = false;
      document.body.style.overflow = 'hidden';
      const closeBtn = lightboxModal.querySelector('.lightbox-close');
      if (closeBtn) closeBtn.focus();
    };

    const closeLightbox = () => {
      if (lightboxModal.hidden) return;
      lightboxModal.hidden = true;
      document.body.style.overflow = '';
      if (lastFocused && typeof lastFocused.focus === 'function') {
        lastFocused.focus();
      }
    };

    lightboxTriggers.forEach((trigger, idx) => {
      trigger.addEventListener('click', () => openLightbox(idx));
    });
    closeEls.forEach(el => el.addEventListener('click', closeLightbox));
    if (prevBtn) prevBtn.addEventListener('click', () => showSlide(activeIndex - 1));
    if (nextBtn) nextBtn.addEventListener('click', () => showSlide(activeIndex + 1));

    document.addEventListener('keydown', event => {
      if (lightboxModal.hidden) return;
      if (event.key === 'Escape') closeLightbox();
      else if (event.key === 'ArrowLeft' && lightboxTriggers.length > 1) showSlide(activeIndex - 1);
      else if (event.key === 'ArrowRight' && lightboxTriggers.length > 1) showSlide(activeIndex + 1);
    });
  }

  // Keep footer copyright year synchronized with client clock.
  const yearEl = document.getElementById('year');
  if (yearEl) {
    yearEl.textContent = String(new Date().getFullYear());
  }
})();
