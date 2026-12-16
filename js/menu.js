/* Opens and closes the page links under the Menu button on the main pages. Styles: /css/main-pages.css */
(function () {
  'use strict';
  var button = document.querySelector('.nav-toggle');
  var links = button && document.getElementById(button.getAttribute('aria-controls'));
  if (!links) return;
  var bar = button.closest('nav');

  function isOpen() { return button.getAttribute('aria-expanded') === 'true'; }
  function setOpen(open) {
    button.setAttribute('aria-expanded', String(open));
    bar.classList.toggle('menu-open', open);
  }

  button.addEventListener('click', function () { setOpen(!isOpen()); });
  document.addEventListener('click', function (e) {
    if (!isOpen() || button.contains(e.target)) return;
    if (!links.contains(e.target) || e.target.closest('a')) setOpen(false);
  });
  document.addEventListener('keydown', function (e) {
    if (e.key !== 'Escape' || !isOpen()) return;
    setOpen(false);
    button.focus();
  });
  bar.addEventListener('focusout', function (e) {
    if (isOpen() && e.relatedTarget && !bar.contains(e.relatedTarget)) setOpen(false);
  });
  window.addEventListener('pageshow', function (e) { if (e.persisted) setOpen(false); });
})();
