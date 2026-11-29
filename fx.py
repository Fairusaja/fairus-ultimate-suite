"""Tampilan, animasi, dan suara FAIRUS ULTIMATE SUITE.

- GSAP + ScrollTrigger : judul per kata, parallax, progress scroll, transisi halaman, confetti
- Motion               : animasi masuk, hover, tekan, dan denyut hasil
- Lenis                : smooth scroll
- Web Audio            : suara klik, hover, ketik, pindah halaman, hasil benar/salah

Streamlit tidak mengizinkan <script> di st.markdown, jadi skrip dimuat lewat komponen
kecil yang menyuntikkannya ke halaman utama. Kalau skrip gagal dimuat, semua konten
tetap muncul sendiri setelah 3 detik.
"""
import json
from html import escape

import streamlit as st
import streamlit.components.v1 as components

HOME = "🏠 Dashboard"
_DESC = {}

FX_CSS = r"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Gabarito:wght@500..900&family=Instrument+Sans:wght@400..700&display=swap');

:root{--paper:#F3F6FB;--ink:#0F1B3D;--cobalt:#2447F5;--mark:#FFE14D;--line:#C9D4EE;--muted:#55627F}

/* ---------- dasar ---------- */
.stApp{
  font-family:'Instrument Sans',system-ui,sans-serif;color:var(--ink);
  background-color:var(--paper);
  background-image:linear-gradient(rgba(36,71,245,.07) 1px,transparent 1px),linear-gradient(90deg,rgba(36,71,245,.07) 1px,transparent 1px);
  background-size:32px 32px;background-attachment:fixed;
}
.stApp [data-testid="stAppViewContainer"],.stApp [data-testid="stHeader"]{background:transparent}
.stApp [data-testid="stMain"]{background:transparent;position:relative;z-index:1}
.stApp .block-container{max-width:1120px;padding-top:2.2rem;padding-bottom:6rem;overflow-x:clip}
.stApp h1,.stApp h2,.stApp h3,.fx-title,.fx-card-t{font-family:'Gabarito','Instrument Sans',sans-serif;letter-spacing:-.02em}
.stApp :is(p,li,label,button,input,textarea,summary,td,th),.stApp [data-testid="stMarkdownContainer"]{font-family:'Instrument Sans',system-ui,sans-serif!important}
.stApp [data-testid="stMarkdownContainer"] :is(p,li,strong,h1,h2,h3,h4),
.stApp [data-testid="stWidgetLabel"] p,.stApp [data-testid="stMetricLabel"] *{color:var(--ink)}
.stApp [data-testid="stCaptionContainer"],.stApp [data-testid="stCaptionContainer"] *{color:var(--muted)}

/* toolbar atas dibersihkan (menu titik tiga tetap ada) */
.stApp [data-testid="stToolbarActions"],.stApp [data-testid="stAppDeployButton"],.stApp .stDeployButton{display:none!important}
/* tombol navigasi tersembunyi: dipicu saat kartu di home diklik */
.stApp [class*="st-key-go_"]{position:absolute!important;width:1px;height:1px;overflow:hidden;opacity:0;pointer-events:none;margin:0;padding:0}
/* iframe pemuat skrip */
.stApp [data-testid="stElementContainer"]:has(iframe[height="0"]),
.stApp .element-container:has(iframe[height="0"]){position:absolute;width:0;height:0;overflow:hidden;margin:0;padding:0;opacity:0;pointer-events:none}

.lenis.lenis-smooth,.stApp [data-testid="stMain"]{scroll-behavior:auto!important}

/* ---------- lapisan efek (dibuat JS) ---------- */
.fx-doodles{position:fixed;inset:0;z-index:0;pointer-events:none;overflow:hidden}
.fx-doodles i{position:absolute;display:block}
#fx-layer{position:fixed;inset:0;pointer-events:none;z-index:2147482000;overflow:hidden}
.fx-bit{position:absolute;display:block;pointer-events:none}
#fx-wipe{position:fixed;inset:0;z-index:2147483000;pointer-events:none;background:var(--ink);box-shadow:0 -14px 0 var(--mark)}
#fx-prog{position:fixed;top:0;left:0;width:100%;height:4px;background:var(--cobalt);transform-origin:0 50%;transform:scaleX(0);z-index:2147481000;pointer-events:none}
#fx-snd{position:fixed;left:14px;bottom:14px;z-index:2147480000;width:46px;height:46px;border-radius:50%;border:2px solid var(--ink);background:#fff;
  box-shadow:3px 3px 0 var(--ink);font-size:1.25rem;line-height:1;cursor:pointer;display:grid;place-items:center;padding:0;transition:transform .15s,box-shadow .15s}
#fx-snd:hover{transform:translate(-1px,-1px);box-shadow:5px 5px 0 var(--ink)}
#fx-snd:active{transform:translate(2px,2px);box-shadow:1px 1px 0 var(--ink)}
#fx-cur{position:fixed;left:0;top:0;width:34px;height:34px;margin:-17px 0 0 -17px;border:2px solid var(--ink);border-radius:50%;pointer-events:none;z-index:2147479000;opacity:0;
  transition:width .2s,height .2s,margin .2s,background .2s,opacity .2s}
#fx-cur.hot{width:56px;height:56px;margin:-28px 0 0 -28px;background:rgba(255,225,77,.4)}

/* ---------- judul per kata ---------- */
@keyframes fxShow{to{opacity:1}}
.fx-title{font-weight:800;line-height:1.04;margin:.3rem 0 1rem;color:var(--ink)}
.fx-h1{font-size:clamp(2rem,4.8vw,3.2rem)}
.fx-h2{font-size:clamp(1.55rem,3.2vw,2.2rem);margin-top:2rem}
.fx-title .w{display:inline-block;overflow:hidden;vertical-align:top;padding:.08em .03em .16em;margin:-.08em .24em -.16em 0}
.fx-title .wi{display:inline-block;opacity:0;animation:fxShow 0s linear 3s forwards}

/* ---------- hero ---------- */
.stApp .hero{
  position:relative;overflow:hidden;border-radius:32px;margin:0 10px 1.8rem 0;
  padding:clamp(1.6rem,4.5vw,3.4rem);min-height:min(66vh,520px);display:flex;align-items:center;
  background-color:var(--ink);color:#fff;border:2px solid var(--ink);box-shadow:10px 10px 0 var(--cobalt);
  background-image:linear-gradient(rgba(255,255,255,.07) 1px,transparent 1px),linear-gradient(90deg,rgba(255,255,255,.07) 1px,transparent 1px);
  background-size:32px 32px;
}
.stApp .hero .hero-inner{position:relative;z-index:2;max-width:760px}
.stApp .hero .fx-title{color:#fff;font-weight:900;line-height:.98;font-size:clamp(2.7rem,8.5vw,5.6rem);margin:0 0 1.1rem}
.stApp .hero p{color:#C9D4EE;font-size:1.12rem;line-height:1.55;max-width:32rem;margin:0 0 .8rem}
.stApp .hero .hero-line{font-family:'Gabarito',sans-serif!important;font-weight:700;font-size:1.35rem;color:#fff;margin:0 0 1.3rem}
.rot{display:inline-grid;overflow:hidden;vertical-align:bottom;padding-bottom:.18em}
.rot b{grid-area:1/1;color:var(--mark);font-weight:800;white-space:nowrap}
.stApp .hero .hero-hint{display:inline-block;font-weight:600;font-size:.92rem;color:var(--mark)}
.hero-shape{position:absolute;z-index:1}
.hero-shape.s1{width:clamp(90px,16vw,170px);aspect-ratio:1;border-radius:50%;background:var(--mark);right:7%;top:12%}
.hero-shape.s2{width:clamp(80px,14vw,150px);aspect-ratio:1;background:var(--cobalt);clip-path:polygon(50% 0,100% 100%,0 100%);right:22%;bottom:9%}
.hero-shape.s3{width:clamp(60px,10vw,110px);aspect-ratio:1;border:4px solid #fff;border-radius:6px;transform:rotate(14deg);right:3%;bottom:14%}

/* ---------- marquee ---------- */
.fx-marquee{overflow:hidden;margin:.4rem 10px 2rem 0;border:2px solid var(--ink);border-radius:14px;background:var(--mark);transform:rotate(-1deg);box-shadow:4px 4px 0 var(--ink)}
.fx-track{display:flex;width:max-content;gap:2.2rem;padding:.7rem 1.1rem;animation:fxMarq 38s linear infinite}
.fx-marquee:hover .fx-track{animation-play-state:paused}
.fx-track span{font-family:'Gabarito',sans-serif;font-weight:800;font-size:1.1rem;color:var(--ink);white-space:nowrap}
@keyframes fxMarq{to{transform:translateX(-50%)}}

/* ---------- kartu ---------- */
.fx-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:1.2rem;margin:.6rem 8px 1.2rem 0}
.fx-card{
  position:relative;border-radius:18px;background:#fff;cursor:pointer;
  border:2px solid var(--ink);box-shadow:5px 5px 0 var(--ink);
  opacity:0;animation:fxShow 0s linear 3s forwards;transition:box-shadow .25s ease;outline:none;
}
.fx-card::before{content:'';position:absolute;inset:0;border-radius:inherit;pointer-events:none;opacity:0;transition:opacity .25s;
  background:radial-gradient(240px circle at var(--mx,50%) var(--my,50%),rgba(36,71,245,.16),transparent 65%)}
.fx-card:hover,.fx-card:focus-visible{box-shadow:9px 9px 0 var(--cobalt)}
.fx-card:hover::before{opacity:1}
.fx-card-in{position:relative;z-index:1;padding:1.1rem 1.1rem 1.25rem}
.fx-ic{width:44px;height:44px;display:grid;place-items:center;font-family:'Gabarito',sans-serif;font-size:1.3rem;font-weight:800;
  border-radius:12px;background:#DCE4FF;border:2px solid var(--ink);margin-bottom:.85rem;transition:transform .3s}
.fx-card:nth-child(even) .fx-ic{background:var(--mark)}
.fx-card:hover .fx-ic{transform:rotate(-10deg) scale(1.12)}
.fx-card-t{font-weight:800;font-size:1.15rem;margin-bottom:.3rem;color:var(--ink)}
.fx-card-d{color:var(--muted);font-size:.93rem;line-height:1.45;min-height:2.8em}
.fx-open{display:inline-block;margin-top:.8rem;font-weight:700;font-size:.85rem;padding:.2rem .7rem;border:2px solid var(--ink);border-radius:999px;
  background:var(--paper);transition:background .2s,transform .2s}
.fx-card:hover .fx-open{background:var(--mark);transform:translateX(4px)}

.stApp [data-testid="stMetric"]{
  background:#fff;border:2px solid var(--ink);border-radius:14px;padding:12px 16px;box-shadow:4px 4px 0 var(--ink);
  opacity:0;animation:fxShow 0s linear 3s forwards;
}
.stApp [data-testid="stMetricValue"]{font-family:'Gabarito',sans-serif;font-weight:800}
.fx-ready .fx-card,.fx-ready [data-testid="stMetric"],.fx-ready .fx-title .wi{animation:none}
.fx-foot{margin:2.5rem 0 0;text-align:center;color:var(--muted);font-size:.9rem}

/* ---------- header halaman tool ---------- */
.tool-head{display:flex;gap:1rem;align-items:center;margin:.4rem 0 1.4rem}
.tool-ic{flex:none;width:64px;height:64px;display:grid;place-items:center;font-size:2rem;border-radius:18px;background:var(--mark);
  border:2px solid var(--ink);box-shadow:4px 4px 0 var(--ink);transform:rotate(-4deg);animation:fxWob .8s cubic-bezier(.2,1.5,.4,1) both}
@keyframes fxWob{from{transform:rotate(-30deg) scale(.3);opacity:0}}
.tool-tx .fx-title{margin:0 0 .25rem}
.stApp .tool-head .tool-d{margin:0;color:var(--muted);font-size:1rem}
.stApp .st-key-back_home button{border-radius:999px;padding:.2rem .9rem;background:#fff}

/* ---------- tombol, input, tab, hasil ---------- */
.stApp .stButton>button{border-radius:999px;font-weight:700;border:2px solid var(--ink);box-shadow:3px 3px 0 var(--ink);transition:transform .15s,box-shadow .15s,background .2s}
.stApp .stButton>button:hover{transform:translate(-1px,-1px);box-shadow:5px 5px 0 var(--ink);border-color:var(--ink)}
.stApp .stButton>button:active{transform:translate(2px,2px);box-shadow:1px 1px 0 var(--ink)}
.stApp .stButton>button[data-testid="stBaseButton-primary"]{background:var(--cobalt);color:#fff}
.stApp .stButton>button[data-testid="stBaseButton-primary"] :is(p,span){color:#fff}
.stApp [data-testid="stButtonGroup"] button{border-radius:999px;border:2px solid var(--ink);font-weight:700;background:#fff;transition:background .2s,transform .15s}
.stApp [data-testid="stButtonGroup"] button:hover{background:var(--mark);transform:translateY(-2px)}
.stApp [data-testid="stBaseButton-pillsActive"],.stApp [data-testid="stBaseButton-pillsActive"] :is(p,span){background:var(--ink);color:#fff}
.stApp div[data-baseweb="input"],.stApp div[data-baseweb="textarea"],.stApp div[data-baseweb="select"]>div{border-radius:12px;transition:box-shadow .2s,border-color .2s}
.stApp div[data-baseweb="input"]:focus-within,.stApp div[data-baseweb="textarea"]:focus-within,.stApp div[data-baseweb="select"]>div:focus-within{
  border-color:var(--cobalt)!important;box-shadow:0 0 0 3px rgba(36,71,245,.2)}
.stApp button[data-baseweb="tab"]{font-weight:700;transition:transform .15s}
.stApp button[data-baseweb="tab"]:hover{transform:translateY(-2px)}
.stApp div[data-baseweb="tab-highlight"]{background:var(--cobalt);height:3px;border-radius:3px}
.stApp [data-testid="stAlert"]{border-radius:14px;border:2px solid var(--ink)}
.stApp [data-testid="stExpander"]{border:2px solid var(--ink);border-radius:14px;background:#fff}

@media (max-width:640px){
  .fx-grid{grid-template-columns:repeat(2,1fr);gap:.9rem}
  .fx-card-in{padding:.9rem .85rem 1rem}.fx-card-d{font-size:.85rem}
  .tool-ic{width:52px;height:52px;font-size:1.6rem}
}
@media (prefers-reduced-motion:reduce){
  .fx-title .wi,.fx-card,.stApp [data-testid="stMetric"]{opacity:1!important;animation:none!important}
  .fx-track,.tool-ic{animation:none}
}
</style>
"""

FX_JS = r"""
(function () {
  var d = document, w = window, root = d.documentElement;
  if (w.__fairusFX) return;
  w.__fairusFX = true;

  var reduce = w.matchMedia && w.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (reduce) { root.classList.add('fx-ready'); return; }

  var CDN = 'https://cdn.jsdelivr.net/npm/';
  function load(src) {
    return new Promise(function (ok, fail) {
      var s = d.createElement('script');
      s.src = CDN + src; s.async = false;
      s.onload = ok;
      s.onerror = function () { fail(new Error(src)); };
      d.head.appendChild(s);
    });
  }
  function optional(src) { return load(src).catch(function () { console.warn('FAIRUS FX: gagal memuat ' + src); }); }
  function mk(tag, id) { var e = d.createElement(tag); if (id) e.id = id; return e; }

  function findScroller(start) {
    var el = start;
    while (el && el !== d.body && el !== root) {
      var oy = w.getComputedStyle(el).overflowY;
      if (oy === 'auto' || oy === 'scroll') return el;
      el = el.parentElement;
    }
    return null;
  }

  function start() {
    var gsap = w.gsap, ScrollTrigger = w.ScrollTrigger, Lenis = w.Lenis, M = w.Motion || w.motion;
    gsap.registerPlugin(ScrollTrigger);

    var app = d.querySelector('[data-testid="stApp"]') || d.body;
    var block = d.querySelector('[data-testid="stMainBlockContainer"], .block-container');
    var scroller = findScroller(block);
    if (scroller) ScrollTrigger.defaults({ scroller: scroller });

    var busy = false, lastMut = 0, lastUser = 0;

    /* ===== Lenis: smooth scroll ===== */
    var lenis = null;
    if (Lenis) {
      lenis = new Lenis({
        wrapper: scroller || w,
        content: scroller ? (block || scroller) : root,
        duration: 1.15,
        easing: function (t) { return Math.min(1, 1.001 - Math.pow(2, -10 * t)); },
        smoothWheel: true,
        prevent: function (node) {
          return !!(node.closest && node.closest('textarea, [data-testid="stDataFrame"], [data-testid="stDataFrameResizable"], [data-lenis-prevent]'));
        }
      });
      lenis.on('scroll', ScrollTrigger.update);
      gsap.ticker.add(function (t) { lenis.raf(t * 1000); });
      gsap.ticker.lagSmoothing(0);
    }
    function toTop() {
      try { if (lenis) lenis.scrollTo(0, { immediate: true, force: true }); } catch (e) {}
      if (scroller) scroller.scrollTop = 0; else w.scrollTo(0, 0);
    }

    /* ===== suara (Web Audio, tanpa file) ===== */
    var AC = w.AudioContext || w.webkitAudioContext, ctx = null, soundOn = true;
    try { soundOn = w.localStorage.getItem('fairus_snd') !== '0'; } catch (e) {}
    function audio() {
      if (!AC) return null;
      if (!ctx) ctx = new AC();
      if (ctx.state === 'suspended') ctx.resume();
      return ctx;
    }
    function tone(f, t0, dur, type, vol, to) {
      var c = audio(); if (!c) return;
      var t = c.currentTime + t0, o = c.createOscillator(), g = c.createGain();
      o.type = type || 'sine'; o.frequency.setValueAtTime(f, t);
      if (to) o.frequency.exponentialRampToValueAtTime(to, t + dur);
      g.gain.setValueAtTime(0.0001, t);
      g.gain.exponentialRampToValueAtTime(vol, t + 0.012);
      g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
      o.connect(g); g.connect(c.destination); o.start(t); o.stop(t + dur + 0.03);
    }
    var SFX = {
      click: function () { tone(640, 0, 0.09, 'triangle', 0.12, 420); },
      tick: function () { tone(1250, 0, 0.03, 'sine', 0.03); },
      key: function () { tone(820 + Math.random() * 260, 0, 0.025, 'square', 0.012); },
      nav: function () { tone(260, 0, 0.3, 'sawtooth', 0.045, 980); tone(1040, 0.22, 0.12, 'sine', 0.07); },
      ok: function () { [523, 659, 784, 1046].forEach(function (f, i) { tone(f, i * 0.09, 0.2, 'sine', 0.11); }); },
      bad: function () { tone(230, 0, 0.18, 'square', 0.06, 150); tone(200, 0.16, 0.22, 'square', 0.06, 120); },
      warn: function () { tone(440, 0, 0.14, 'triangle', 0.09); tone(440, 0.17, 0.14, 'triangle', 0.09); },
      info: function () { tone(700, 0, 0.1, 'sine', 0.08, 900); }
    };
    function play(n) { if (soundOn && SFX[n]) { try { SFX[n](); } catch (e) {} } }

    /* ===== lapisan efek ===== */
    var layer = mk('div', 'fx-layer'), wipe = mk('div', 'fx-wipe'), prog = mk('div', 'fx-prog'), snd = mk('button', 'fx-snd');
    d.body.appendChild(layer); d.body.appendChild(wipe); d.body.appendChild(prog); d.body.appendChild(snd);
    gsap.set(wipe, { yPercent: 100 });
    snd.type = 'button';
    function paintSnd() {
      snd.textContent = soundOn ? '🔊' : '🔇';
      snd.setAttribute('aria-pressed', String(soundOn));
      snd.setAttribute('aria-label', soundOn ? 'Matikan suara' : 'Nyalakan suara');
    }
    paintSnd();
    snd.addEventListener('click', function () {
      soundOn = !soundOn;
      try { w.localStorage.setItem('fairus_snd', soundOn ? '1' : '0'); } catch (e) {}
      paintSnd();
      if (soundOn) SFX.ok();
    });
    gsap.to(prog, { scaleX: 1, ease: 'none', scrollTrigger: { start: 0, end: 'max', scrub: 0.2 } });

    if (w.matchMedia('(hover: hover) and (pointer: fine)').matches) {
      var cur = mk('div', 'fx-cur'); d.body.appendChild(cur);
      var qx = gsap.quickTo(cur, 'x', { duration: 0.25, ease: 'power3' });
      var qy = gsap.quickTo(cur, 'y', { duration: 0.25, ease: 'power3' });
      d.addEventListener('pointermove', function (e) { qx(e.clientX); qy(e.clientY); cur.style.opacity = 1; });
      d.addEventListener('pointerover', function (e) {
        var hot = e.target.closest && e.target.closest('a, button, [role="button"], [role="tab"], input, textarea, .fx-card');
        cur.classList.toggle('hot', !!hot);
      });
      d.documentElement.addEventListener('mouseleave', function () { cur.style.opacity = 0; });
    }

    /* konfeti & percikan */
    function bit(x, y, spread, dur, i, fall) {
      var cols = ['#0F1B3D', '#2447F5', '#FFE14D', '#8FA8FF'];
      var p = d.createElement('i'), s = 6 + Math.random() * 8, k = Math.random();
      p.className = 'fx-bit';
      p.style.cssText = 'width:' + s + 'px;height:' + s + 'px;left:' + x + 'px;top:' + y + 'px;background:' + cols[i % 4] +
        ';border-radius:' + (k < 0.4 ? '50%' : '2px') + (k > 0.7 ? ';clip-path:polygon(50% 0,100% 100%,0 100%)' : '');
      layer.appendChild(p);
      var a = Math.random() * Math.PI * 2, r = spread * (0.4 + Math.random() * 0.6);
      gsap.fromTo(p, { scale: 0 }, { scale: 1, x: Math.cos(a) * r, y: Math.sin(a) * r - (fall ? 60 : 0),
        rotation: (Math.random() - 0.5) * 540, duration: dur * 0.4, ease: 'power2.out' });
      gsap.to(p, { opacity: 0, y: '+=' + (fall ? 160 : 30), duration: dur * 0.6, delay: dur * 0.4, ease: 'power1.in',
        onComplete: function () { p.remove(); } });
    }
    function burst(x, y, n, spread, dur, fall) { for (var i = 0; i < n; i++) bit(x, y, spread, dur, i, fall); }

    /* ===== transisi halaman ===== */
    function runTransition(action) {
      if (busy) return;
      busy = true;
      wipe.style.pointerEvents = 'auto';
      var guard = setTimeout(function () { busy = false; wipe.style.pointerEvents = 'none'; gsap.set(wipe, { yPercent: 100 }); }, 6000);
      gsap.to(wipe, { yPercent: 0, duration: 0.32, ease: 'power3.in', onComplete: function () {
        var t0 = Date.now(); lastMut = t0; action();
        (function wait() {
          var now = Date.now();
          if ((now - lastMut > 260 && now - t0 > 420) || now - t0 > 2600) {
            clearTimeout(guard);
            toTop();
            busy = false;
            scan();
            gsap.to(wipe, { yPercent: -100, duration: 0.5, ease: 'power3.out', onComplete: function () {
              gsap.set(wipe, { yPercent: 100 }); wipe.style.pointerEvents = 'none';
            } });
          } else { setTimeout(wait, 60); }
        })();
      } });
    }
    function openTool(card) {
      if (busy) return;
      var btn = d.querySelector('.st-key-go_' + card.getAttribute('data-go') + ' button');
      if (!btn) return;
      play('nav');
      var r = card.getBoundingClientRect();
      burst(r.left + r.width / 2, r.top + r.height / 2, 12, 80, 0.8, false);
      runTransition(function () { btn.click(); });
    }

    /* ===== interaksi global: suara + percikan ===== */
    ['pointerdown', 'keydown', 'change'].forEach(function (ev) {
      d.addEventListener(ev, function () { lastUser = Date.now(); }, true);
    });
    d.addEventListener('pointerdown', function () { audio(); }, true);
    d.addEventListener('click', function (e) {
      if (!e.isTrusted) return;
      var t = e.target; if (!t.closest || t.closest('#fx-snd')) return;
      var card = t.closest('.fx-card[data-go]');
      if (card) { openTool(card); return; }
      if (t.closest('.st-key-back_home button')) { play('nav'); runTransition(function () {}); return; }
      var hit = t.closest('button, [role="tab"], [role="option"], [data-baseweb="checkbox"], [data-baseweb="radio"], [data-baseweb="select"]');
      if (!hit) return;
      play('click');
      if (hit.matches('button, [role="tab"]')) burst(e.clientX, e.clientY, 7, 38, 0.7, false);
    }, true);
    d.addEventListener('keydown', function (e) {
      if ((e.key === 'Enter' || e.key === ' ') && e.target.matches && e.target.matches('.fx-card[data-go]')) {
        e.preventDefault(); openTool(e.target);
      }
    }, true);
    var lastHover = null, lastKey = 0;
    d.addEventListener('pointerover', function (e) {
      if (e.pointerType !== 'mouse' || !e.target.closest) return;
      var c = e.target.closest('.fx-card, .stButton button');
      if (c && c !== lastHover) { lastHover = c; if (ctx && ctx.state === 'running') play('tick'); }
      else if (!c) { lastHover = null; }
    });
    d.addEventListener('input', function (e) {
      var now = Date.now();
      if (now - lastKey < 70) return;
      lastKey = now;
      if (e.target.matches && e.target.matches('input, textarea')) play('key');
    }, true);

    /* ===== umpan balik hasil: suara + denyut + konfeti ===== */
    var lastFb = 0;
    function alertKind(a) {
      var n = a.querySelector('[data-baseweb="notification"]'), k = (n && n.getAttribute('kind')) || '';
      if (!k) { var c = a.querySelector('[data-testid^="stAlertContent"]'); k = c ? c.getAttribute('data-testid') : ''; }
      k = k.toLowerCase();
      if (/positive|success/.test(k)) return 'ok';
      if (/negative|error/.test(k)) return 'bad';
      if (/warning/.test(k)) return 'warn';
      return 'info';
    }
    function feedback(muts) {
      var now = Date.now();
      if (now - lastUser > 1800 || now - lastFb < 350) return;
      var hit = null, added = false;
      for (var i = 0; i < muts.length && !hit; i++) {
        var m = muts[i], t = m.target.nodeType === 1 ? m.target : m.target.parentElement;
        var a = t && t.closest ? t.closest('[data-testid="stAlert"]') : null;
        if (!a && m.addedNodes) {
          for (var j = 0; j < m.addedNodes.length && !a; j++) {
            var nd = m.addedNodes[j];
            if (nd.nodeType === 1) {
              a = nd.matches('[data-testid="stAlert"]') ? nd : nd.querySelector('[data-testid="stAlert"]');
              if (a) added = true;
            }
          }
        }
        if (a) hit = a;
      }
      if (!hit) return;
      lastFb = now;
      var kind = alertKind(hit);
      play(kind);
      if (M) M.animate(hit, { scale: [0.95, 1] }, { duration: 0.4, ease: [0.22, 1, 0.36, 1] });
      if (kind === 'ok' && added) {
        var r = hit.getBoundingClientRect();
        burst(r.left + r.width / 2, r.top + r.height / 2, 24, 160, 1.3, true);
      }
    }

    /* ===== GSAP + ScrollTrigger: judul muncul per kata ===== */
    function revealTitles() {
      var n = 0;
      d.querySelectorAll('.fx-title').forEach(function (el) {
        var sig = el.textContent;
        if (el.__fxSig === sig) return;
        if (el.__fxTween) {
          if (el.__fxTween.scrollTrigger) el.__fxTween.scrollTrigger.kill();
          el.__fxTween.kill();
        }
        el.__fxSig = sig; n++;
        el.__fxTween = gsap.fromTo(el.querySelectorAll('.wi'),
          { yPercent: 115, opacity: 0 },
          { yPercent: 0, opacity: 1, duration: 0.9, ease: 'power4.out', stagger: 0.08,
            scrollTrigger: { trigger: el, start: 'top 90%', toggleActions: 'play none none reverse' } });
      });
      return n;
    }

    /* ===== hero: parallax scroll + parallax mouse ===== */
    function heroParallax() {
      var n = 0;
      d.querySelectorAll('.hero:not([data-fxp])').forEach(function (h) {
        h.setAttribute('data-fxp', '1'); n++;
        var st = { trigger: h, start: 'top top', end: 'bottom top', scrub: true };
        var shifts = [{ y: 110, rotation: 40 }, { y: -70, rotation: -25 }, { y: 50, rotation: 60 }];
        var shapes = h.querySelectorAll('.hero-shape');
        shapes.forEach(function (s, i) {
          var to = shifts[i % shifts.length];
          gsap.to(s, { y: to.y, rotation: to.rotation, ease: 'none', scrollTrigger: st });
        });
        var inner = h.querySelector('.hero-inner');
        if (inner) gsap.to(inner, { y: -50, opacity: 0.3, ease: 'none', scrollTrigger: st });
        h.addEventListener('pointermove', function (e) {
          if (e.pointerType !== 'mouse') return;
          var r = h.getBoundingClientRect(), nx = (e.clientX - r.left) / r.width - 0.5, ny = (e.clientY - r.top) / r.height - 0.5;
          shapes.forEach(function (s, i) {
            gsap.to(s, { xPercent: -nx * (30 + i * 18), yPercent: -ny * (30 + i * 18), duration: 0.6, ease: 'power2.out', overwrite: 'auto' });
          });
        });
      });
      return n;
    }

    /* ===== hero: kata berputar ===== */
    function rotators() {
      var n = 0;
      d.querySelectorAll('.rot:not([data-fxr])').forEach(function (r) {
        r.setAttribute('data-fxr', '1'); n++;
        var items = r.querySelectorAll('b'), i = 0;
        if (items.length < 2) return;
        gsap.set(items, { yPercent: 110, opacity: 0 });
        gsap.set(items[0], { yPercent: 0, opacity: 1 });
        var iv = setInterval(function () {
          if (!r.isConnected) { clearInterval(iv); return; }
          var cur = items[i], nxt = items[(i + 1) % items.length];
          i = (i + 1) % items.length;
          gsap.to(cur, { yPercent: -110, opacity: 0, duration: 0.5, ease: 'power3.in' });
          gsap.fromTo(nxt, { yPercent: 110, opacity: 0 }, { yPercent: 0, opacity: 1, duration: 0.55, ease: 'power3.out', delay: 0.15 });
        }, 2400);
      });
      return n;
    }

    /* ===== Motion: masuk + hover kartu, tilt dan sorotan ===== */
    var batch = 0, batchTimer = 0;
    function revealCards() {
      if (!M) return 0;
      var n = 0;
      d.querySelectorAll('.fx-card:not([data-fx]), [data-testid="stMetric"]:not([data-fx])').forEach(function (el) {
        el.setAttribute('data-fx', '1'); n++;
        M.inView(el, function () {
          if (el.__fxIn) return;
          el.__fxIn = true;
          var i = batch++ % 6;
          clearTimeout(batchTimer);
          batchTimer = setTimeout(function () { batch = 0; }, 150);
          M.animate(el, { opacity: [0, 1], y: [48, 0], scale: [0.94, 1] },
                    { duration: 0.75, delay: i * 0.08, ease: [0.22, 1, 0.36, 1] });
        }, { root: scroller || undefined, amount: 0.25 });
        M.hover(el, function () {
          M.animate(el, { y: -8, scale: 1.025 }, { type: 'spring', stiffness: 320, damping: 18 });
          return function () { M.animate(el, { y: 0, scale: 1 }, { type: 'spring', stiffness: 260, damping: 22 }); };
        });
        var inner = el.querySelector('.fx-card-in');
        if (inner) {
          el.addEventListener('pointermove', function (e) {
            if (e.pointerType !== 'mouse') return;
            var r = el.getBoundingClientRect(), x = (e.clientX - r.left) / r.width, y = (e.clientY - r.top) / r.height;
            el.style.setProperty('--mx', (x * 100) + '%'); el.style.setProperty('--my', (y * 100) + '%');
            gsap.to(inner, { rotateY: (x - 0.5) * 12, rotateX: (0.5 - y) * 12, transformPerspective: 700, duration: 0.35, ease: 'power2.out', overwrite: 'auto' });
          });
          el.addEventListener('pointerleave', function () {
            gsap.to(inner, { rotateX: 0, rotateY: 0, duration: 0.5, ease: 'power3.out', overwrite: 'auto' });
          });
        }
        if (M.press) {
          M.press(el, function () {
            M.animate(el, { scale: 0.97 }, { duration: 0.1 });
            return function () { M.animate(el, { scale: 1.025 }, { type: 'spring', stiffness: 400, damping: 16 }); };
          });
        }
      });
      return n;
    }

    /* ===== Motion: blok baru di halaman tool masuk halus ===== */
    function revealBlocks() {
      if (!M) return 0;
      var n = 0;
      d.querySelectorAll('[data-testid="stMainBlockContainer"] > [data-testid="stVerticalBlock"] > [data-testid="stElementContainer"]:not([data-fxb])').forEach(function (el) {
        el.setAttribute('data-fxb', '1');
        if (String(el.className).indexOf('st-key-go_') > -1) return;
        if (el.querySelector('.hero, .fx-grid, .fx-title, .tool-head, .fx-marquee, iframe[height="0"]')) return;
        n++;
        M.animate(el, { opacity: [0, 1], y: [18, 0] }, { duration: 0.5, ease: [0.22, 1, 0.36, 1], delay: Math.min(n, 6) * 0.05 });
      });
      return n;
    }

    /* ===== bentuk melayang di latar ===== */
    function doodles() {
      if (d.getElementById('fx-doodles')) return;
      var wrap = mk('div', 'fx-doodles'); wrap.className = 'fx-doodles'; wrap.setAttribute('aria-hidden', 'true');
      var defs = [
        [6, 14, 'width:46px;height:46px;border-radius:50%;background:#FFE14D;opacity:.55'],
        [88, 22, 'width:38px;height:38px;border:3px solid #0F1B3D;border-radius:6px;opacity:.14'],
        [12, 62, 'width:44px;height:44px;background:#2447F5;clip-path:polygon(50% 0,100% 100%,0 100%);opacity:.16'],
        [92, 70, 'width:22px;height:22px;border-radius:50%;background:#2447F5;opacity:.2'],
        [48, 6, 'width:60px;height:60px;border:3px solid #2447F5;border-radius:50%;opacity:.14'],
        [76, 90, 'width:30px;height:30px;background:#FFE14D;border-radius:4px;opacity:.5'],
        [30, 90, 'width:34px;height:34px;background:#0F1B3D;clip-path:polygon(50% 0,100% 100%,0 100%);opacity:.08']
      ];
      defs.forEach(function (df) {
        var s = d.createElement('i');
        s.style.cssText = 'left:' + df[0] + '%;top:' + df[1] + '%;' + df[2];
        wrap.appendChild(s);
        gsap.to(s, { y: '+=' + (22 + Math.random() * 20), x: '+=' + (10 + Math.random() * 14), rotation: '+=' + (30 + Math.random() * 50),
          duration: 4 + Math.random() * 3, yoyo: true, repeat: -1, ease: 'sine.inOut' });
      });
      app.insertBefore(wrap, app.firstChild);
    }

    /* ===== pindai ulang setiap Streamlit menggambar elemen baru ===== */
    var refreshTimer = 0;
    function scan() {
      if (busy) return;
      ScrollTrigger.getAll().forEach(function (t) {
        if (t.trigger && !t.trigger.isConnected) t.kill();
      });
      var fresh = revealTitles() + heroParallax() + revealCards() + revealBlocks() + rotators();
      if (fresh) {
        clearTimeout(refreshTimer);
        refreshTimer = setTimeout(function () {
          ScrollTrigger.refresh();
          if (lenis) lenis.resize();
        }, 250);
      }
    }

    root.classList.add('fx-ready');
    doodles();
    scan();

    var raf = 0;
    new MutationObserver(function (muts) {
      lastMut = Date.now();
      if (!busy) feedback(muts);
      if (raf) return;
      raf = requestAnimationFrame(function () { raf = 0; scan(); });
    }).observe(app, { childList: true, subtree: true, characterData: true });
  }

  load('gsap@3.13.0/dist/gsap.min.js')
    .then(function () { return load('gsap@3.13.0/dist/ScrollTrigger.min.js'); })
    .then(function () { return optional('lenis@1.3.4/dist/lenis.min.js'); })
    .then(function () { return optional('motion@12/dist/motion.js'); })
    .then(start)
    .catch(function (e) { console.warn('FAIRUS FX nonaktif:', e); });
})();
"""

_LOADER = """
<script>
(function () {
  try {
    var p = window.parent;
    if (p.__fairusFXInjected) return;
    p.__fairusFXInjected = true;
    var s = p.document.createElement('script');
    s.textContent = __CODE__;
    p.document.head.appendChild(s);
  } catch (e) { console.warn('FAIRUS FX nonaktif:', e); }
})();
</script>
"""


def inject_fx():
    """Pasang CSS dan muat GSAP, ScrollTrigger, Lenis, Motion. Panggil sekali di awal app."""
    st.markdown(FX_CSS, unsafe_allow_html=True)
    code = json.dumps(FX_JS).replace("</", "<\\/")
    components.html(_LOADER.replace("__CODE__", code), height=0)


def set_descriptions(mapping):
    """mapping: {ikon: deskripsi singkat} dipakai untuk header halaman tool."""
    _DESC.update(mapping)


# ---------- helper HTML ----------
def _words(text):
    return "".join(
        f'<span class="w"><span class="wi">{escape(w)}</span></span>' for w in text.split()
    )


def _title_html(text, level, extra):
    return (
        f'<div class="fx-title {extra}" role="heading" aria-level="{level}" '
        f'aria-label="{escape(text)}">{_words(text)}</div>'
    )


def _home():
    st.session_state.page = HOME


def _goto(page):
    st.session_state.page = page


def page_title(text):
    """Header halaman tool: tombol kembali, ikon, judul per kata, dan deskripsi singkat."""
    icon, _, title = text.partition(" ")
    st.button("Beranda", key="back_home", icon=":material/arrow_back:", on_click=_home)
    st.markdown(
        '<div class="tool-head">'
        f'<div class="tool-ic">{escape(icon)}</div>'
        f'<div class="tool-tx">{_title_html(title, 1, "fx-h1")}'
        f'<p class="tool-d">{escape(_DESC.get(icon, ""))}</p></div>'
        '</div>',
        unsafe_allow_html=True,
    )


def section_title(text):
    st.markdown(_title_html(text, 2, "fx-h2"), unsafe_allow_html=True)


def render_hero(title, subtitle, phrases=()):
    rot = ""
    if phrases:
        rot = ('<p class="hero-line">Siap untuk <span class="rot">'
               + "".join(f"<b>{escape(p)}</b>" for p in phrases) + "</span>?</p>")
    st.markdown(
        '<div class="hero">'
        '<div class="hero-shape s1"></div><div class="hero-shape s2"></div><div class="hero-shape s3"></div>'
        '<div class="hero-inner">'
        f'{_title_html(title, 1, "fx-hero")}'
        f'<p>{escape(subtitle)}</p>{rot}'
        '<span class="hero-hint">Pilih tool di bawah untuk mulai</span>'
        '</div></div>',
        unsafe_allow_html=True,
    )


def render_marquee(items):
    row = "".join(f"<span>{escape(i)}</span>" for i in items)
    st.markdown(f'<div class="fx-marquee" aria-hidden="true"><div class="fx-track">{row}{row}</div></div>',
                unsafe_allow_html=True)


def render_tools(items):
    """items: list (nomor, nama_halaman, deskripsi). Kartu bisa diklik; tombol Streamlit
    tersembunyi di belakangnya yang benar-benar memindahkan halaman."""
    cards = []
    for i, page, desc in items:
        icon, _, title = page.partition(" ")
        cards.append(
            f'<div class="fx-card" role="button" tabindex="0" data-go="{i}" aria-label="Buka {escape(title)}">'
            '<div class="fx-card-in">'
            f'<div class="fx-ic">{escape(icon)}</div>'
            f'<div class="fx-card-t">{escape(title)}</div>'
            f'<div class="fx-card-d">{escape(desc)}</div>'
            '<span class="fx-open">Buka</span>'
            '</div></div>'
        )
    st.markdown(f'<div class="fx-grid">{"".join(cards)}</div>', unsafe_allow_html=True)
    for i, page, _ in items:
        st.button(page, key=f"go_{i}", on_click=_goto, args=(page,))


def render_footer():
    st.markdown('<div class="fx-foot">Dibuat oleh <b>Fairus</b> · Versi 3.0 · Python + Streamlit</div>',
                unsafe_allow_html=True)
