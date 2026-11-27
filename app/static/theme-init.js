/* Runs before styles load, avoiding a flash of the opposite theme. */
(() => {
  document.documentElement.classList.add('js');
  let preference;
  try { preference = localStorage.getItem('axiora-theme'); } catch (_) { /* Storage may be disabled. */ }
  const dark = preference ? preference === 'dark' : window.matchMedia?.('(prefers-color-scheme: dark)').matches;
  document.documentElement.dataset.theme = dark ? 'dark' : 'light';
})();
