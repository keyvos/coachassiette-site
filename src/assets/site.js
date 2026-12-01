/* Coach Assiette — site public. Aucun cookie, aucune mesure d'audience, aucune requête vers l'extérieur. */
(function(){
  'use strict';
  var doc = document.documentElement;
  doc.classList.add('js');

  // Menu sur téléphone
  var btn = document.querySelector('.menu-btn'), nav = document.getElementById('nav');
  if (btn && nav){
    btn.addEventListener('click', function(){
      var open = btn.getAttribute('aria-expanded') !== 'true';
      btn.setAttribute('aria-expanded', String(open));
      nav.classList.toggle('open', open);
    });
    nav.addEventListener('click', function(e){
      if (e.target.closest('a')){ btn.setAttribute('aria-expanded', 'false'); nav.classList.remove('open'); }
    });
    document.addEventListener('keydown', function(e){
      if (e.key === 'Escape' && nav.classList.contains('open')){ btn.setAttribute('aria-expanded', 'false'); nav.classList.remove('open'); btn.focus(); }
    });
  }

  // Trait sous l'en-tête quand on descend
  var top = document.querySelector('.top');
  if (top){
    var onScroll = function(){ top.classList.toggle('scrolled', window.scrollY > 8); };
    window.addEventListener('scroll', onScroll, {passive:true}); onScroll();
  }

  // L'assiette : l'analyse se pose une seule fois
  var fig = document.querySelector('.plate-fig');
  if (fig){
    var go = function(){ requestAnimationFrame(function(){ fig.classList.add('go'); }); };
    var img = fig.querySelector('img');
    if (img && !img.complete){ img.addEventListener('load', go); img.addEventListener('error', go); setTimeout(go, 1500); } else go();
  }

  // Bienveillant ou Strict
  var sw = document.querySelector('.tone-switch');
  if (sw){
    var bubble = document.getElementById('tone-bubble'), txt = document.getElementById('tone-text');
    sw.addEventListener('click', function(e){
      var b = e.target.closest('button[data-tone]'); if (!b) return;
      sw.querySelectorAll('button').forEach(function(x){ x.setAttribute('aria-pressed', String(x === b)); });
      bubble.setAttribute('data-tone', b.dataset.tone);
      txt.textContent = b.dataset.text;
    });
  }

  // Simulateur du forfait coach : −5 € par client abonné, jamais sous 0 €
  document.querySelectorAll('[data-sim]').forEach(function(sim){
    var range = sim.querySelector('input[type=range]'), out = sim.querySelector('output.n');
    var rows = sim.querySelectorAll('[data-base]');
    var fmt = function(v){ return v === 0 ? 'Gratuit' : v + ' €'; };
    var update = function(){
      var n = parseInt(range.value, 10) || 0;
      out.textContent = n;
      rows.forEach(function(r){
        var base = parseInt(r.dataset.base, 10), v = Math.max(0, base - 5 * n), el = r.querySelector('.now');
        el.textContent = fmt(v); el.classList.toggle('free', v === 0);
      });
      range.setAttribute('aria-valuetext', n + (n > 1 ? ' clients abonnés' : ' client abonné'));
    };
    range.addEventListener('input', update); update();
  });

  // Barre « Essayer » en bas de l'écran du téléphone, seulement quand aucun autre bouton d'essai n'est visible
  var bar = document.querySelector('.sticky-cta');
  var watch = document.querySelectorAll('[data-cta-watch]');
  if (bar && watch.length && 'IntersectionObserver' in window){
    var visible = new Set();
    var io = new IntersectionObserver(function(entries){
      entries.forEach(function(en){ if (en.isIntersecting) visible.add(en.target); else visible.delete(en.target); });
      var passedHero = window.scrollY > 300;
      var show = passedHero && visible.size === 0;
      bar.classList.toggle('show', show);
      bar.setAttribute('aria-hidden', String(!show));
      bar.querySelector('a').tabIndex = show ? 0 : -1;
    }, {threshold:0});
    watch.forEach(function(w){ io.observe(w); });
    window.addEventListener('scroll', function(){
      var show = window.scrollY > 300 && visible.size === 0;
      bar.classList.toggle('show', show); bar.setAttribute('aria-hidden', String(!show)); bar.querySelector('a').tabIndex = show ? 0 : -1;
    }, {passive:true});
  }
})();
