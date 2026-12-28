/* The slab rail across the top of the homepage hero (markup: hero_rail in build-site.py).
   Each slab is a small pendulum. Anything that moves its hook swings it: sliding in on load,
   swiping the rail on a phone, a mouse brushing past, or the slab next to it.
   Without this file, or with reduced motion on, the slabs just hang there. */
(function () {
  'use strict';
  var rail = document.querySelector('[data-hero-rail]');
  if (!rail || !window.requestAnimationFrame || matchMedia('(prefers-reduced-motion: reduce)').matches) return;

  var row = rail.querySelector('.hero-rail__row');
  var K = 24, DAMP = 1.5, REACH = 24;           // spring (about 1.3 s a swing), air, most degrees it can lean
  var items = [].map.call(row.children, function (el, i) {
    return { el: el, body: el.firstElementChild, shine: el.querySelector('i'), a: 0, v: 0, t: 0, tv: 0, tt: 0,
             x: null, vx: 0, w: 0, h: 0, left: 0, p: i * 1.9 };
  });
  var seen = false, frame = 0, last = 0, clock = 0, loose = 0, jolt = 9000;

  function measure() {
    items.forEach(function (o) { o.w = o.el.offsetWidth; o.h = o.el.offsetHeight; o.left = o.el.offsetLeft; });
  }

  function step(dt, track) {
    var i, o, n, xs = track && items.map(function (q) { return q.w ? q.el.getBoundingClientRect().left : 0; });
    for (i = 0; i < items.length; i++) {
      o = items[i];
      if (!o.w) continue;
      var pull = 0;
      if (track) {
        var vx = o.x === null ? 0 : (xs[i] - o.x) / dt;
        pull = o.x === null ? 0 : Math.max(-jolt, Math.min(jolt, (vx - o.vx) / dt)) * 0.09;
        o.x = xs[i]; o.vx = vx;
      } else { o.x = null; o.vx = 0; }
      var air = Math.sin(clock * 1.25 + o.p) * 26 + Math.sin(clock * 0.7 + o.p * 2.3) * 14;
      o.v += (-K * o.a - DAMP * o.v + pull + air) * dt;
      o.a += o.v * dt;
      if (o.a > REACH) { o.a = REACH; o.v *= -0.3; } else if (o.a < -REACH) { o.a = -REACH; o.v *= -0.3; }
      o.tv += (-60 * (o.t - o.tt) - 5 * o.tv) * dt;
      o.t += o.tv * dt;
    }
    // neighbours knock into each other instead of passing through
    for (i = 0; i < items.length - 1; i++) {
      o = items[i]; n = items[i + 1];
      if (!o.w || !n.w) continue;
      var room = (n.left - o.left - o.w) / (Math.min(o.h, n.h) * 0.0175) + 1.5;   // degrees of lean before they touch
      var over = (n.a - o.a) - room;
      if (over > 0) {
        o.a += over / 2; n.a -= over / 2;
        if (n.v > o.v) { var s = o.v; o.v = n.v * 0.85; n.v = s * 0.85; }
      }
    }
  }

  function draw() {
    items.forEach(function (o) {
      if (!o.w) return;
      o.body.style.transform = 'perspective(900px) rotate(' + o.a.toFixed(2) + 'deg) rotateY(' + o.t.toFixed(2) + 'deg)';
      if (o.shine) o.shine.style.transform = 'translateX(' + ((o.a * 9 + o.t * 7) % 260).toFixed(1) + '%) skewX(-18deg)';
    });
  }

  function loop(now) {
    frame = 0;
    if (!seen || document.hidden) { last = 0; return; }
    var dt = last ? Math.min(0.034, (now - last) / 1000) : 0.016;
    last = now; clock += dt;
    step(dt, now < loose);
    draw();
    frame = requestAnimationFrame(loop);
  }
  function wake() { if (!frame && seen && !document.hidden) { last = 0; frame = requestAnimationFrame(loop); } }

  // hooks slide on load and on a swipe; only then is it worth asking the browser where they are
  loose = performance.now() + 3200;
  row.addEventListener('scroll', function () {
    var now = performance.now();
    if (now > loose) jolt = 36000;              // a swipe is a sharper tug than the slide on load
    loose = Math.max(loose, now + 250);
  }, { passive: true });

  var px = null, pt = 0;
  document.addEventListener('pointermove', function (e) {
    if (e.pointerType === 'touch' || !seen) return;
    var r = row.getBoundingClientRect(), vx = px === null ? 0 : (e.clientX - px) / Math.max(8, e.timeStamp - pt);
    px = e.clientX; pt = e.timeStamp;
    var inside = e.clientY > r.top && e.clientY < r.bottom, at = e.clientX - r.left + row.scrollLeft;
    items.forEach(function (o) {
      var off = (at - o.left - o.w / 2) / (o.w / 2 || 1), on = inside && Math.abs(off) < 1 && e.clientY < r.top + o.h + 20;
      o.tt = on ? off * 20 : 0;
      if (on) o.v = Math.max(-150, Math.min(150, o.v - Math.max(-3, Math.min(3, vx)) * 9));
    });
  }, { passive: true });

  measure();
  addEventListener('resize', measure);
  addEventListener('load', measure);
  document.addEventListener('visibilitychange', wake);
  if ('IntersectionObserver' in window) {
    new IntersectionObserver(function (es) { seen = es[es.length - 1].isIntersecting; wake(); }).observe(rail);
  } else { seen = true; wake(); }
  rail.__items = items;   // for the shop's own tests
})();
