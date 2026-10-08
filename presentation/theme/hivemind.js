/* HIVEMIND workshop theme behaviour — simplified fork of the Lambda World 2025
   deck's hivemind.js. Removed: the dual-presenter (IG/IB) initials indicator
   and its slidechanged handler. Kept: bracketed h1/h2 headings and the footer
   logo. Section progress chrome: outer.v24.M3a–c (M3c layout). Per-slide fill
   within a break-bounded round: outer.v24.M3e. */

/* Pinned last-section next copy — must match build-deck LAST_SECTION_NEXT. */
const LAST_SECTION_NEXT = 'close';

Reveal.on('ready', () => {
  // Bracket h1s (cyan) and h2s (red), except on the title slide.
  document.querySelectorAll('.reveal h1').forEach((h) => {
    if (h.dataset.bracketed || h.closest('.title-slide')) return;
    h.innerHTML =
      '<span style="color:#00c5db">[</span>' + h.innerHTML + '<span style="color:#00c5db">]</span>';
    h.dataset.bracketed = 'true';
  });
  document.querySelectorAll('.reveal h2').forEach((h) => {
    if (h.dataset.bracketed || h.closest('.title-slide')) return;
    h.innerHTML =
      '<span style="color:#f93030">[</span>' + h.innerHTML + '<span style="color:#f93030">]</span>';
    h.dataset.bracketed = 'true';
  });

  // Footer HIVEMIND logo (once).
  if (!document.querySelector('.reveal .footer-brand')) {
    const footer = document.createElement('div');
    footer.className = 'footer-brand';
    const img = document.createElement('img');
    img.src = 'assets/images/Logotype.svg';
    img.alt = 'HIVEMIND';
    footer.appendChild(img);
    document.querySelector('.reveal').appendChild(footer);
  }

  // Deck title in the footer (was top-right; M3a moves it off the header).
  if (!document.querySelector('.reveal .presentation-title')) {
    const label = document.createElement('div');
    label.className = 'presentation-title';
    label.textContent = document.title || 'HIVEMIND Workshop';
    document.querySelector('.reveal').appendChild(label);
  }

  initProgressChrome();
  updateProgressChrome(Reveal.getCurrentSlide());
  Reveal.on('slidechanged', (event) => {
    updateProgressChrome(event.currentSlide);
  });
});

function initProgressChrome() {
  if (document.querySelector('.reveal .deck-progress')) return;
  const root = document.createElement('div');
  root.className = 'deck-progress is-hidden';
  root.setAttribute('aria-hidden', 'true');
  root.innerHTML =
    '<span class="deck-progress-index"></span>' +
    '<div class="deck-progress-bar" role="presentation">' +
    // Full-width dashed track underneath; solid elapsed covers it as we advance.
    '<div class="deck-progress-track"></div>' +
    '<div class="deck-progress-elapsed"></div>' +
    '<div class="deck-progress-dots"></div>' +
    '</div>' +
    '<span class="deck-progress-next"></span>';
  document.querySelector('.reveal').appendChild(root);
}

function updateProgressChrome(slide) {
  const chrome = document.querySelector('.reveal .deck-progress');
  if (!chrome) return;

  // M3e: prefer per-slide round progress; fall back to section-only (M3c) if absent.
  const hasRound = slide && slide.dataset && slide.dataset.roundSlide !== undefined
    && slide.dataset.roundSlide !== '';
  const hasSection = slide && slide.dataset && slide.dataset.sectionIndex !== undefined
    && slide.dataset.sectionIndex !== '';

  if (!hasRound && !hasSection) {
    chrome.classList.add('is-hidden');
    chrome.setAttribute('aria-hidden', 'true');
    return;
  }

  const idx = hasRound
    ? Number(slide.dataset.roundSlide)
    : Number(slide.dataset.sectionIndex);
  const count = hasRound
    ? Number(slide.dataset.roundCount || '0')
    : Number(slide.dataset.sectionCount || '0');
  const nextTitle = (slide.dataset && slide.dataset.sectionNext) || '';
  if (!count || Number.isNaN(idx)) {
    chrome.classList.add('is-hidden');
    chrome.setAttribute('aria-hidden', 'true');
    return;
  }

  chrome.classList.remove('is-hidden');
  chrome.setAttribute('aria-hidden', 'false');
  chrome.dataset.progressIndex = String(idx);
  if (hasRound) {
    chrome.dataset.roundIndex = slide.dataset.roundIndex || '';
  }

  chrome.querySelector('.deck-progress-index').textContent = idx + 1 + ' / ' + count;
  chrome.querySelector('.deck-progress-next').textContent =
    'Next: ' + (nextTitle || LAST_SECTION_NEXT);

  const pct = count <= 1 ? 100 : (idx / (count - 1)) * 100;
  // Dashed track is always full-width in CSS; only the solid cover grows.
  chrome.querySelector('.deck-progress-elapsed').style.width = pct + '%';

  const dots = chrome.querySelector('.deck-progress-dots');
  // Rebuild dots when the active round (or section fallback) size changes.
  const dotKey = hasRound
    ? 'r' + (slide.dataset.roundIndex || '') + ':' + count
    : 's:' + count;
  if (dots.dataset.dotKey !== dotKey) {
    dots.innerHTML = '';
    dots.dataset.dotKey = dotKey;
    dots.dataset.sectionCount = String(count);
    for (let i = 0; i < count; i++) {
      const dot = document.createElement('span');
      dot.className = 'deck-progress-dot';
      const left = count <= 1 ? 50 : (i / (count - 1)) * 100;
      dot.style.left = left + '%';
      dots.appendChild(dot);
    }
  }

  Array.prototype.forEach.call(dots.children, (dot, i) => {
    dot.classList.toggle('is-elapsed', i <= idx);
    dot.classList.toggle('is-current', i === idx);
    dot.classList.toggle('is-remain', i > idx);
  });
}
