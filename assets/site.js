/* =========================================================
   Atelier de Travail 2026 — comportements communs
   Écouteurs délégués sur document : menu.js (distant) réécrit
   le <header> via innerHTML, ce qui détruirait des écouteurs directs.
   ========================================================= */
(function () {
  var d = document, html = d.documentElement;
  var ROOT = html.getAttribute('data-root') || '';
  var FONTS = ['Calligraphie', 'Signal', 'Console', 'Georgia', 'Segoe', 'Trebuchet', 'Constantia', 'Candara', 'Palatino'];

  function store(k, v) {
    try {
      if (v === undefined) return localStorage.getItem(k);
      localStorage.setItem(k, v);
    } catch (e) { return null; }
  }

  /* ---------- Libellés de la barre d'outils ---------- */
  function refreshToolbar() {
    var dark = html.getAttribute('data-theme') !== 'light';
    d.querySelectorAll('.tb-theme .tb-label').forEach(function (el) { el.textContent = dark ? 'Mode clair' : 'Mode sombre'; });
    var f = +(html.getAttribute('data-font') || 0) % FONTS.length;
    d.querySelectorAll('.tb-font .tb-label').forEach(function (el) { el.textContent = 'Police : ' + FONTS[f]; });
  }

  /* ---------- Lecteur musique : fenêtre indépendante ---------- */
  function openMusic() {
    var url = ROOT + 'musique/lecteur.html';
    var w = window.open('', 'lecteurPascal', 'width=440,height=620,resizable=yes,scrollbars=yes');
    if (!w) { location.href = url; return; } // popup bloquée : on ouvre dans l'onglet
    var fresh = false;
    // Fenêtre neuve = about:blank lisible ; fenêtre déjà chargée = autre origine (file://) → exception.
    try { fresh = !w.location.href || w.location.href === 'about:blank'; } catch (e) { fresh = false; }
    if (fresh) w.location.href = new URL(url, location.href).href; // sinon on la laisse jouer
    w.focus();
  }

  d.addEventListener('click', function (e) {
    var b = e.target.closest('[data-action]');
    if (!b) return;
    var a = b.getAttribute('data-action');
    if (a === 'music') { e.preventDefault(); openMusic(); }
    else if (a === 'theme') {
      var t = html.getAttribute('data-theme') === 'light' ? 'dark' : 'light';
      html.setAttribute('data-theme', t); store('theme', t); refreshToolbar();
    } else if (a === 'font') {
      var f = (+(html.getAttribute('data-font') || 0) + 1) % FONTS.length;
      html.setAttribute('data-font', f); store('uifont', f); refreshToolbar();
    }
  });

  /* ---------- Filtre sur la page ---------- */
  function initFilter() {
    var q = d.getElementById('filtre');
    if (!q) return;
    q.addEventListener('input', function () {
      var v = q.value.trim().toLowerCase();
      d.querySelectorAll('.media-card[data-name]').forEach(function (c) {
        c.style.display = c.getAttribute('data-name').toLowerCase().indexOf(v) === -1 ? 'none' : '';
      });
    });
  }

  /* ---------- Vidéos : dimensions lues par le lecteur intégré ----------
     Taille, dimensions des images et durée des MP3 sont écrites à la génération (le JS en file://
     ne peut pas les lire de façon fiable). */
  function fmtTime(s) {
    if (!isFinite(s)) return '';
    s = Math.round(s);
    return Math.floor(s / 60) + ' min ' + String(s % 60).padStart(2, '0') + ' s';
  }
  function initMedia() {
    d.querySelectorAll('.media-card video').forEach(function (vid) {
      var out = vid.closest('.media-card').querySelector('.dims');
      if (out) vid.addEventListener('loadedmetadata', function () {
        out.textContent = vid.videoWidth + ' × ' + vid.videoHeight + ' px · ' + fmtTime(vid.duration);
      });
    });
  }

  /* ---------- Lightbox ---------- */
  var lb, lbBody, lbCap, items = [], cur = 0;
  function buildLightbox() {
    lb = d.createElement('div');
    lb.className = 'lightbox';
    lb.setAttribute('role', 'dialog');
    lb.setAttribute('aria-modal', 'true');
    lb.innerHTML = '<button type="button" class="lb-btn lb-close" aria-label="Fermer">✕</button>' +
      '<button type="button" class="lb-btn lb-prev" aria-label="Précédent">‹</button>' +
      '<button type="button" class="lb-btn lb-next" aria-label="Suivant">›</button>' +
      '<div class="lb-body"><div class="lb-content"></div><div class="lb-caption"></div></div>';
    d.body.appendChild(lb);
    lbBody = lb.querySelector('.lb-content');
    lbCap = lb.querySelector('.lb-caption');
    lb.addEventListener('click', function (e) {
      if (e.target === lb || e.target.closest('.lb-close')) close();
      else if (e.target.closest('.lb-prev')) step(-1);
      else if (e.target.closest('.lb-next')) step(1);
    });
  }
  function render() {
    var el = items[cur];
    var name = el.getAttribute('data-name');
    var href = el.getAttribute('data-src') || el.getAttribute('src');
    lbBody.innerHTML = '';
    var im = d.createElement('img');
    im.src = href; im.alt = name;
    lbBody.appendChild(im);
    lbCap.innerHTML = '';
    var a = d.createElement('a');
    a.href = href; a.textContent = name; a.setAttribute('download', '');
    lbCap.append((cur + 1) + ' / ' + items.length + ' — ', a);
  }
  function open(el) {
    items = Array.prototype.filter.call(d.querySelectorAll('[data-lb]'), function (x) {
      return x.offsetParent !== null && !x.closest('details:not([open])'); // ignore filtrés et tiroirs repliés
    });
    cur = Math.max(0, items.indexOf(el));
    render();
    lb.classList.add('open');
    lb.querySelector('.lb-close').focus();
  }
  function close() { lb.classList.remove('open'); lbBody.innerHTML = ''; }
  function step(n) { cur = (cur + n + items.length) % items.length; render(); }

  function initLightbox() {
    if (!d.querySelector('[data-lb]')) return;
    buildLightbox();
    d.addEventListener('click', function (e) {
      var t = e.target.closest('[data-lb]');
      if (t) open(t);
    });
    d.addEventListener('keydown', function (e) {
      if (!lb.classList.contains('open')) return;
      if (e.key === 'Escape') close();
      else if (e.key === 'ArrowLeft') step(-1);
      else if (e.key === 'ArrowRight') step(1);
    });
  }

  /* ---------- Curseur animé (§3.1, modèle : curseur voulu.jpg) ----------
     Anneau fin en pointillés (rouge, orange au survol) qui tourne lentement autour du point,
     petits points lumineux qui flottent dedans, traînée bokeh rouge / orange qui s'estompe et
     rétrécit en quelques dixièmes de seconde. Discret au repos. Overlay en pointer-events: none.
     Jamais créé sur écran tactile (aucun pointermove « mouse »). */
  function initCursor() {
    // Toujours actif, y compris si Windows a coupé les « Effets d'animation » (demande de Pascal).
    var ring = d.createElement('div'), cv = d.createElement('canvas');
    ring.className = 'fx-ring'; cv.className = 'fx-trail';
    ring.setAttribute('aria-hidden', 'true'); cv.setAttribute('aria-hidden', 'true');
    ring.innerHTML = '<i class="fx-dash"></i><i class="fx-pt a"></i><i class="fx-pt b"></i><i class="fx-pt c"></i>';
    var ctx = cv.getContext('2d'), W = 0, H = 0;
    var SOMBRE = ['255,42,74', '255,122,61'], CLAIR = ['200,16,46', '214,90,20']; // rouge / orange, comme curseur voulu.jpg
    var parts = [], mx = -200, my = -200, rx = -200, ry = -200, lx = null, ly = null, shown = false, alt = 0, calme;

    function resize() {
      var dpr = Math.min(2, window.devicePixelRatio || 1);
      W = innerWidth; H = innerHeight;
      cv.width = W * dpr; cv.height = H * dpr;
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    }
    function emit(x, y, n, vitesse) {
      var pal = html.getAttribute('data-theme') === 'light' ? CLAIR : SOMBRE;
      for (var i = 0; i < n && parts.length < 160; i++) {
        var a = Math.random() * Math.PI * 2, v = Math.random() * vitesse;
        parts.push({
          x: x + (Math.random() - .5) * 10, y: y + (Math.random() - .5) * 10,
          vx: Math.cos(a) * v, vy: Math.sin(a) * v,
          r: 2 + Math.random() * 7, c: pal[alt++ % 2],
          vie: 1, usure: 1 / (18 + Math.random() * 22) // 0,3 à 0,7 s à 60 images/s
        });
      }
    }
    function attach() {
      d.body.appendChild(cv); d.body.appendChild(ring);
      html.classList.add('fx-cursor');
      resize(); addEventListener('resize', resize);
      shown = true;
    }
    d.addEventListener('pointermove', function (e) {
      if (e.pointerType !== 'mouse') return;
      mx = e.clientX; my = e.clientY;
      if (!shown) { attach(); rx = mx; ry = my; }
      ring.classList.add('vif'); clearTimeout(calme);
      calme = setTimeout(function () { ring.classList.remove('vif'); }, 350); // « presque invisible » au repos
      if (lx !== null) { // une particule tous les ~6 px parcourus
        var n = Math.min(4, Math.floor(Math.hypot(mx - lx, my - ly) / 6));
        if (n) { emit(mx, my, n, .5); lx = mx; ly = my; }
      } else { lx = mx; ly = my; }
    }, { passive: true });
    d.addEventListener('mouseover', function (e) {
      ring.classList.toggle('hover', !!e.target.closest('a, button, select, summary, [data-lb], [data-action], video, audio'));
    });
    d.addEventListener('mousedown', function () { ring.classList.add('down'); emit(mx, my, 14, 2.4); });
    d.addEventListener('mouseup', function () { ring.classList.remove('down'); });
    d.addEventListener('mouseleave', function () { ring.style.opacity = 0; });
    d.addEventListener('mouseenter', function () { ring.style.opacity = ''; });

    (function loop() {
      // le point actif est (mx, my) : l'anneau, centré dessus, le rejoint avec un léger retard
      rx += (mx - rx) * .3; ry += (my - ry) * .3;
      ring.style.transform = 'translate(' + rx + 'px,' + ry + 'px)';
      if (shown) {
        ctx.clearRect(0, 0, W, H);
        ctx.globalCompositeOperation = html.getAttribute('data-theme') === 'light' ? 'source-over' : 'lighter';
        for (var i = parts.length - 1; i >= 0; i--) {
          var p = parts[i];
          p.x += p.vx; p.y += p.vy; p.vx *= .94; p.vy *= .94; p.vie -= p.usure;
          if (p.vie <= 0) { parts.splice(i, 1); continue; }
          var r = p.r * (0.35 + 0.65 * p.vie) * 2.4; // rétrécit en s'éteignant
          var g = ctx.createRadialGradient(p.x, p.y, 0, p.x, p.y, r);
          g.addColorStop(0, 'rgba(' + p.c + ',' + (.85 * p.vie) + ')');
          g.addColorStop(.45, 'rgba(' + p.c + ',' + (.4 * p.vie) + ')');
          g.addColorStop(1, 'rgba(' + p.c + ',0)');
          ctx.fillStyle = g;
          ctx.beginPath(); ctx.arc(p.x, p.y, r, 0, Math.PI * 2); ctx.fill();
        }
        ctx.globalCompositeOperation = 'source-over';
      }
      requestAnimationFrame(loop);
    })();
  }

  function start() {
    refreshToolbar();
    initFilter(); initMedia(); initLightbox(); initCursor();
    // menu.js réécrit le header au DOMContentLoaded : on remet les libellés juste après.
    d.addEventListener('DOMContentLoaded', function () { setTimeout(refreshToolbar, 0); });
  }
  // Script placé en fin de <body> : le DOM est prêt. Ne pas attendre DOMContentLoaded,
  // qui reste bloqué tant que menu.js (distant, defer) n'a pas répondu.
  start();
})();
