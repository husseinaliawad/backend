/* Inlined after fonts.css, before the page styles and the first text paint. */
(() => {
  'use strict';
  const root = document.documentElement;
  const fonts = document.fonts;
  // Without the API, @font-face's finite block period remains the native fallback.
  if (!fonts || typeof fonts.load !== 'function') return;

  let finished = false;
  let deadline;
  const finish = state => {
    if (finished) return;
    finished = true;
    window.clearTimeout(deadline);
    root.dataset.fontState = state;
  };
  // Install the escape hatch before hiding any glyphs. Late fonts cannot replace
  // the pinned fallback on a timed-out page; a subsequent navigation can retry.
  deadline = window.setTimeout(() => finish('fallback'), 1800);
  root.dataset.fontState = 'pending';

  try {
    const arabic = root.lang === 'ar';
    const sample = '\u0627\u0644\u0639\u0631\u0628\u064a\u0629 AXIORA 0123456789';
    const required = arabic ? [
      ['400 16px "IBM Plex Sans Arabic"', sample],
      ['500 16px "IBM Plex Sans Arabic"', sample],
      ['600 16px "IBM Plex Sans Arabic"', sample],
      ['500 16px "Alexandria"', sample]
    ] : [['400 16px "Manrope"', 'AXIORA 0123456789']];
    const loaded = Promise.all(required.map(([font, text]) => fonts.load(font, text).then(faces => {
      if (!faces.length) throw new Error('Required local font face unavailable');
    })));
    const parsed = document.readyState === 'loading'
      ? new Promise(resolve => document.addEventListener('DOMContentLoaded', resolve, { once: true }))
      : Promise.resolve();

    // The second wait also covers Latin extensions actually present in content.
    // It does not request unused script subsets or the other language's fonts.
    Promise.all([loaded, parsed])
      .then(() => fonts.ready)
      .then(() => finish(required.every(([font, text]) => fonts.check(font, text)) ? 'ready' : 'fallback'))
      .catch(() => finish('fallback'));
  } catch (_) {
    finish('fallback');
  }
})();
