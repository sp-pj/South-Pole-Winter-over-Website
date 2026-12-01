// Small enhancements: day counter, sun status, photo lightbox. The site works fine without JS.
(function () {
  // Days at Pole, days until home, and progress through the year
  var j = document.getElementById('journey');
  if (j) {
    var start = new Date(j.dataset.start + 'T00:00:00Z').getTime();
    var end = new Date(j.dataset.end + 'T00:00:00Z').getTime();
    var now = Date.now(), day = 86400000;
    var here = Math.floor((now - start) / day) + 1;
    var left = Math.ceil((end - now) / day);
    if (here > 0) {
      document.getElementById('day-count').textContent = here;
    } else {
      // Before arrival: count down to it instead
      document.getElementById('day-count').textContent = Math.ceil((start - now) / day);
      j.querySelector('.stat-label').textContent = 'days until I arrive';
    }
    document.getElementById('home-count').textContent = left > 0 ? left : 'Home!';
    var pct = Math.min(100, Math.max(0, (now - start) / (end - start) * 100));
    document.getElementById('progress-fill').style.width = pct.toFixed(1) + '%';
  }

  // At the South Pole the sun sets once a year (~Mar 21) and rises once (~Sep 22).
  var ss = document.getElementById('sun-status');
  if (ss) {
    var now = new Date(), y = now.getUTCFullYear();
    var set = Date.UTC(y, 2, 21), rise = Date.UTC(y, 8, 22), t = now.getTime();
    var label = document.getElementById('sun-label');
    if (t >= set && t < rise) {
      ss.textContent = Math.ceil((rise - t) / 86400000);
      label.textContent = 'days until sunrise';
    } else {
      var nextSet = t < set ? set : Date.UTC(y + 1, 2, 21);
      ss.textContent = Math.ceil((nextSet - t) / 86400000);
      label.textContent = 'days until sunset';
    }
  }

  // Theme switch in the footer: Auto (by date), Day, or Night. Remembered per browser.
  var root = document.documentElement;
  function autoSeason() {
    var n = new Date(), y = n.getUTCFullYear();
    return (n >= new Date(Date.UTC(y, 2, 21)) && n < new Date(Date.UTC(y, 8, 22))) ? 'night' : 'day';
  }
  function currentPick() { try { return localStorage.getItem('season') || 'auto'; } catch (e) { return 'auto'; } }
  function applyPick(pick) {
    try { pick === 'auto' ? localStorage.removeItem('season') : localStorage.setItem('season', pick); } catch (e) {}
    root.setAttribute('data-season', pick === 'auto' ? autoSeason() : pick);
    document.querySelectorAll('.season-switch button').forEach(function (b) {
      b.setAttribute('aria-pressed', b.dataset.pick === pick ? 'true' : 'false');
    });
  }
  var startPick = (location.hash === '#night' || location.hash === '#day') ? location.hash.slice(1) : currentPick();
  document.querySelectorAll('.season-switch button').forEach(function (b) {
    b.setAttribute('aria-pressed', b.dataset.pick === startPick ? 'true' : 'false');
    b.addEventListener('click', function () { applyPick(b.dataset.pick); });
  });

  // Lightbox: tap any photo to view it large; swipe or use arrow keys to move.
  var lb = document.getElementById('lightbox');
  if (!lb) return;
  var img = lb.querySelector('img'), cap = lb.querySelector('figcaption');
  var links = [], i = 0;
  function show(n) {
    i = (n + links.length) % links.length;
    img.src = links[i].href;
    cap.textContent = links[i].dataset.caption || '';
    lb.hidden = false;
    document.body.style.overflow = 'hidden';
  }
  function close() { lb.hidden = true; img.removeAttribute('src'); document.body.style.overflow = ''; }
  document.querySelectorAll('[data-gallery] a').forEach(function (a) {
    links.push(a);
    a.addEventListener('click', function (e) { e.preventDefault(); show(links.indexOf(a)); });
  });
  lb.querySelector('.lb-close').onclick = close;
  lb.querySelector('.lb-prev').onclick = function () { show(i - 1); };
  lb.querySelector('.lb-next').onclick = function () { show(i + 1); };
  lb.addEventListener('click', function (e) { if (e.target === lb) close(); });
  document.addEventListener('keydown', function (e) {
    if (lb.hidden) return;
    if (e.key === 'Escape') close();
    if (e.key === 'ArrowLeft') show(i - 1);
    if (e.key === 'ArrowRight') show(i + 1);
  });
  var x0 = null;
  lb.addEventListener('touchstart', function (e) { x0 = e.touches[0].clientX; }, { passive: true });
  lb.addEventListener('touchend', function (e) {
    if (x0 === null) return;
    var dx = e.changedTouches[0].clientX - x0;
    if (Math.abs(dx) > 50) show(dx < 0 ? i + 1 : i - 1);
    x0 = null;
  });
})();
