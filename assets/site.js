// Menu button on phones, and the red path line that follows the reader's scroll.
(function () {
  var btn = document.querySelector('.menu');
  var nav = document.getElementById('nav');
  if (btn && nav) {
    btn.addEventListener('click', function () {
      var open = nav.classList.toggle('is-open');
      btn.setAttribute('aria-expanded', open ? 'true' : 'false');
      btn.setAttribute('aria-label', open ? 'Close menu' : 'Open menu');
    });
    nav.addEventListener('click', function (e) {
      if (e.target.tagName === 'A') {
        nav.classList.remove('is-open');
        btn.setAttribute('aria-expanded', 'false');
        btn.setAttribute('aria-label', 'Open menu');
      }
    });
  }

  var list = document.querySelector('.path__list');
  if (!list) return;
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)');
  var ticking = false;
  function update() {
    ticking = false;
    if (reduce.matches) { list.style.setProperty('--fill', 1); return; }
    var r = list.getBoundingClientRect();
    var seen = (window.innerHeight * 0.7 - r.top) / r.height;
    list.style.setProperty('--fill', Math.max(0, Math.min(1, seen)).toFixed(3));
  }
  function onScroll() { if (!ticking) { ticking = true; requestAnimationFrame(update); } }
  window.addEventListener('scroll', onScroll, { passive: true });
  window.addEventListener('resize', onScroll);
  if (reduce.addEventListener) reduce.addEventListener('change', update);
  update();
})();

// Stories: the arrows move one story at a time; swiping and arrow keys work on the strip itself.
(function () {
  var track = document.getElementById('stories-track');
  var nav = document.querySelector('.stories__nav');
  if (!track || !nav) return;
  var slides = track.children;
  var count = nav.querySelector('.stories__count');
  var prev = nav.querySelector('[data-dir="-1"]');
  var next = nav.querySelector('[data-dir="1"]');
  nav.hidden = false;
  function current() {
    var step = slides.length > 1 ? slides[1].offsetLeft - slides[0].offsetLeft : track.clientWidth;
    return Math.max(0, Math.min(slides.length - 1, Math.round(track.scrollLeft / step)));
  }
  var target = null;
  function go(dir) {
    var base = target !== null ? target : current();
    target = Math.max(0, Math.min(slides.length - 1, base + dir));
    track.scrollTo({ left: slides[target].offsetLeft - slides[0].offsetLeft });
  }
  function update() {
    target = null;
    var i = current();
    count.textContent = (i + 1) + ' / ' + slides.length;
    prev.disabled = i === 0;
    next.disabled = i === slides.length - 1;
  }
  prev.addEventListener('click', function () { go(-1); });
  next.addEventListener('click', function () { go(1); });
  track.addEventListener('keydown', function (e) {
    if (e.key === 'ArrowRight') { e.preventDefault(); go(1); }
    if (e.key === 'ArrowLeft') { e.preventDefault(); go(-1); }
  });
  var t;
  track.addEventListener('scroll', function () { clearTimeout(t); t = setTimeout(update, 120); }, { passive: true });
  window.addEventListener('resize', update);
  update();
})();
