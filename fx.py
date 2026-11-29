"""Tampilan & animasi FAIRUS ULTIMATE SUITE.

- GSAP + ScrollTrigger : judul muncul per kata saat di-scroll, parallax bentuk di hero
- Motion               : animasi masuk dan hover pada kartu / metric
- Lenis                : smooth scroll

Streamlit tidak mengizinkan <script> di st.markdown, jadi skrip dimuat lewat
komponen kecil yang menyuntikkannya ke halaman utama. Kalau skrip gagal dimuat,
semua konten tetap muncul sendiri setelah 3 detik.
"""
import json
from html import escape

import streamlit as st
import streamlit.components.v1 as components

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
.stApp [data-testid="stAppViewContainer"],.stApp [data-testid="stMain"],.stApp [data-testid="stHeader"]{background:transparent}
.stApp .block-container{max-width:1120px;padding-top:2.2rem;padding-bottom:5rem}
.stApp h1,.stApp h2,.stApp h3,.fx-title,.fx-card-t{font-family:'Gabarito','Instrument Sans',sans-serif;letter-spacing:-.02em}
.stApp [data-testid="stMarkdownContainer"] :is(p,li,strong,h1,h2,h3,h4),
.stApp [data-testid="stWidgetLabel"] p,.stApp [data-testid="stMetricLabel"] *{color:var(--ink)}
.stApp [data-testid="stCaptionContainer"],.stApp [data-testid="stCaptionContainer"] *{color:var(--muted)}
.stApp :is(p,li,label,button,input,textarea,summary,td,th),.stApp [data-testid="stMarkdownContainer"]{font-family:'Instrument Sans',system-ui,sans-serif!important}

/* ---------- toolbar atas dibersihkan (menu titik tiga tetap ada) ---------- */
.stApp [data-testid="stToolbarActions"],.stApp [data-testid="stAppDeployButton"],.stApp .stDeployButton{display:none!important}

/* ---------- Lenis ---------- */
.lenis.lenis-smooth,.stApp [data-testid="stMain"]{scroll-behavior:auto!important}

/* iframe pemuat skrip disembunyikan */
.stApp [data-testid="stElementContainer"]:has(iframe[height="0"]),
.stApp .element-container:has(iframe[height="0"]){position:absolute;width:0;height:0;overflow:hidden;margin:0;padding:0;opacity:0;pointer-events:none}

/* ---------- judul per kata ---------- */
@keyframes fxShow{to{opacity:1}}
.fx-title{font-weight:800;line-height:1.04;margin:.3rem 0 1rem;color:var(--ink)}
.fx-h1{font-size:clamp(2rem,4.8vw,3.2rem)}
.fx-h2{font-size:clamp(1.55rem,3.2vw,2.2rem);margin-top:2rem}
.fx-title .w{display:inline-block;overflow:hidden;vertical-align:top;padding:.08em .03em .16em;margin:-.08em .24em -.16em 0}
.fx-title .wi{display:inline-block;opacity:0;animation:fxShow 0s linear 3s forwards}

/* ---------- hero ---------- */
.stApp .hero{
  position:relative;overflow:hidden;border-radius:32px;margin:0 10px 2.4rem 0;
  padding:clamp(1.6rem,4.5vw,3.4rem);min-height:min(62vh,500px);display:flex;align-items:center;
  background-color:var(--ink);color:#fff;border:2px solid var(--ink);box-shadow:10px 10px 0 var(--cobalt);
  background-image:linear-gradient(rgba(255,255,255,.07) 1px,transparent 1px),linear-gradient(90deg,rgba(255,255,255,.07) 1px,transparent 1px);
  background-size:32px 32px;
}
.stApp .hero .hero-inner{position:relative;z-index:2;max-width:760px}
.stApp .hero .fx-title{color:#fff;font-weight:900;line-height:.98;font-size:clamp(2.7rem,8.5vw,5.6rem);margin:0 0 1.1rem}
.stApp .hero p{color:#C9D4EE;font-size:1.12rem;line-height:1.55;max-width:32rem;margin:0 0 1.4rem}
.stApp .hero .hero-hint{display:inline-block;font-weight:600;font-size:.92rem;color:var(--mark)}
.hero-shape{position:absolute;z-index:1}
.hero-shape.s1{width:clamp(90px,16vw,170px);aspect-ratio:1;border-radius:50%;background:var(--mark);right:7%;top:12%}
.hero-shape.s2{width:clamp(80px,14vw,150px);aspect-ratio:1;background:var(--cobalt);clip-path:polygon(50% 0,100% 100%,0 100%);right:22%;bottom:9%}
.hero-shape.s3{width:clamp(60px,10vw,110px);aspect-ratio:1;border:4px solid #fff;border-radius:6px;transform:rotate(14deg);right:3%;bottom:14%}

/* ---------- kartu ---------- */
.fx-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:1.2rem;margin:.6rem 8px 1.2rem 0}
.fx-card{
  position:relative;padding:1.15rem 1.15rem 1.3rem;border-radius:18px;background:#fff;
  border:2px solid var(--ink);box-shadow:5px 5px 0 var(--ink);
  opacity:0;animation:fxShow 0s linear 3s forwards;transition:box-shadow .25s ease;
}
.fx-card:hover{box-shadow:9px 9px 0 var(--cobalt)}
.fx-ic{width:44px;height:44px;display:grid;place-items:center;font-family:'Gabarito',sans-serif;font-size:1.3rem;font-weight:800;
  border-radius:12px;background:#DCE4FF;border:2px solid var(--ink);margin-bottom:.85rem}
.fx-card:nth-child(even) .fx-ic{background:var(--mark)}
.fx-card-t{font-weight:800;font-size:1.2rem;margin-bottom:.3rem;color:var(--ink)}
.fx-card-d{color:var(--muted);font-size:.96rem;line-height:1.5}

.stApp [data-testid="stMetric"]{
  background:#fff;border:2px solid var(--ink);border-radius:14px;padding:12px 16px;box-shadow:4px 4px 0 var(--ink);
  opacity:0;animation:fxShow 0s linear 3s forwards;
}
.stApp [data-testid="stMetricValue"]{font-family:'Gabarito',sans-serif;font-weight:800}
.fx-ready .fx-card,.fx-ready [data-testid="stMetric"],.fx-ready .fx-title .wi{animation:none}

/* ---------- sidebar & navigasi ---------- */
.stApp section[data-testid="stSidebar"]{background:#fff;border-right:2px solid var(--ink)}
.stApp section[data-testid="stSidebar"] [data-testid="stButton"],.stApp section[data-testid="stSidebar"] .stButton{width:100%}
.stApp section[data-testid="stSidebar"] .stButton>button{
  width:100%;justify-content:flex-start;text-align:left;padding:.55rem .85rem;border-radius:14px;
  background:transparent;border:2px solid transparent;box-shadow:none;transform:none;font-weight:600;
  transition:background .2s,border-color .2s,box-shadow .2s;
}
.stApp section[data-testid="stSidebar"] .stButton>button p{margin:0;font-size:1.02rem;text-align:left}
.stApp section[data-testid="stSidebar"] .stButton>button:hover{background:var(--mark);border-color:var(--ink);box-shadow:3px 3px 0 var(--ink);transform:none}
.stApp section[data-testid="stSidebar"] .stButton>button:active{box-shadow:none;transform:none}
.stApp section[data-testid="stSidebar"] .stButton>button[data-testid="stBaseButton-primary"]{background:var(--ink);border-color:var(--ink);box-shadow:4px 4px 0 var(--cobalt)}

/* ---------- tombol, input, tab ---------- */
.stApp .stButton>button{border-radius:999px;font-weight:700;border:2px solid var(--ink);box-shadow:3px 3px 0 var(--ink);transition:transform .15s,box-shadow .15s}
.stApp .stButton>button:hover{transform:translate(-1px,-1px);box-shadow:5px 5px 0 var(--ink);border-color:var(--ink)}
.stApp .stButton>button:active{transform:translate(2px,2px);box-shadow:1px 1px 0 var(--ink)}
.stApp .stButton>button[data-testid="stBaseButton-primary"]{background:var(--cobalt);color:#fff}
.stApp .stButton>button[data-testid="stBaseButton-primary"] :is(p,span){color:#fff}
.stApp div[data-baseweb="input"],.stApp div[data-baseweb="textarea"],.stApp div[data-baseweb="select"]>div{border-radius:12px}
.stApp button[data-baseweb="tab"]{font-weight:700}
.stApp div[data-baseweb="tab-highlight"]{background:var(--cobalt);height:3px;border-radius:3px}
.stApp [data-testid="stAlert"]{border-radius:14px;border:2px solid var(--ink)}
.stApp [data-testid="stExpander"]{border:2px solid var(--ink);border-radius:14px;background:#fff}

@media (prefers-reduced-motion:reduce){
  .fx-title .wi,.fx-card,.stApp [data-testid="stMetric"]{opacity:1!important;animation:none!important}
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

    var block = d.querySelector('[data-testid="stMainBlockContainer"], .block-container');
    var scroller = findScroller(block);
    if (scroller) ScrollTrigger.defaults({ scroller: scroller });

    /* ---- Lenis: smooth scroll ---- */
    var lenis = null;
    if (Lenis) {
      lenis = new Lenis({
        wrapper: scroller || w,
        content: scroller ? (block || scroller) : root,
        duration: 1.15,
        easing: function (t) { return Math.min(1, 1.001 - Math.pow(2, -10 * t)); },
        smoothWheel: true,
        prevent: function (node) {
          return !!(node.closest && node.closest('textarea, [data-testid="stDataFrame"], [data-lenis-prevent]'));
        }
      });
      lenis.on('scroll', ScrollTrigger.update);
      gsap.ticker.add(function (t) { lenis.raf(t * 1000); });
      gsap.ticker.lagSmoothing(0);
    }

    /* ---- GSAP + ScrollTrigger: judul muncul per kata ---- */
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
          {
            yPercent: 0, opacity: 1, duration: 0.9, ease: 'power4.out', stagger: 0.08,
            scrollTrigger: { trigger: el, start: 'top 90%', toggleActions: 'play none none reverse' }
          });
      });
      return n;
    }

    /* ---- GSAP + ScrollTrigger: parallax bentuk di hero ---- */
    function heroParallax() {
      var n = 0;
      d.querySelectorAll('.hero:not([data-fxp])').forEach(function (h) {
        h.setAttribute('data-fxp', '1'); n++;
        var st = { trigger: h, start: 'top top', end: 'bottom top', scrub: true };
        var shifts = [{ y: 110, rotation: 40 }, { y: -70, rotation: -25 }, { y: 50, rotation: 60 }];
        h.querySelectorAll('.hero-shape').forEach(function (s, i) {
          var to = shifts[i % shifts.length];
          gsap.to(s, { y: to.y, rotation: to.rotation, ease: 'none', scrollTrigger: st });
        });
        var inner = h.querySelector('.hero-inner');
        if (inner) gsap.to(inner, { y: -50, opacity: 0.3, ease: 'none', scrollTrigger: st });
      });
      return n;
    }

    /* ---- Motion: animasi masuk + hover kartu ---- */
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
          return function () {
            M.animate(el, { y: 0, scale: 1 }, { type: 'spring', stiffness: 260, damping: 22 });
          };
        });
      });
      return n;
    }

    /* ---- GSAP + Motion: menu navigasi sidebar ---- */
    function playNav() {
      var btns = d.querySelectorAll('section[data-testid="stSidebar"] .stButton > button');
      if (!btns.length) return;
      gsap.killTweensOf(btns);
      gsap.fromTo(btns, { x: -28, opacity: 0 },
        { x: 0, opacity: 1, duration: 0.55, ease: 'power3.out', stagger: 0.05, delay: 0.08, clearProps: 'transform,opacity' });
    }
    function navFx() {
      var btns = d.querySelectorAll('section[data-testid="stSidebar"] .stButton > button:not([data-fxn])');
      if (!btns.length) return 0;
      btns.forEach(function (b) {
        b.setAttribute('data-fxn', '1');
        if (!M) return;
        M.hover(b, function () {
          M.animate(b, { x: 8 }, { type: 'spring', stiffness: 380, damping: 20 });
          return function () { M.animate(b, { x: 0 }, { type: 'spring', stiffness: 300, damping: 24 }); };
        });
        if (M.press) {
          M.press(b, function () {
            M.animate(b, { scale: 0.96 }, { duration: 0.1 });
            return function () { M.animate(b, { scale: 1 }, { type: 'spring', stiffness: 400, damping: 15 }); };
          });
        }
      });
      playNav();
      var sb = d.querySelector('section[data-testid="stSidebar"]');
      if (sb && !sb.__fxObs) {
        sb.__fxObs = true;
        new MutationObserver(function () {
          if (sb.getAttribute('aria-expanded') === 'true') playNav();
        }).observe(sb, { attributes: true, attributeFilter: ['aria-expanded'] });
      }
      return btns.length;
    }

    /* ---- pindai ulang setiap Streamlit menggambar elemen baru ---- */
    var refreshTimer = 0;
    function scan() {
      ScrollTrigger.getAll().forEach(function (t) {
        if (t.trigger && !t.trigger.isConnected) t.kill();
      });
      var fresh = revealTitles() + heroParallax() + revealCards() + navFx();
      if (fresh) {
        clearTimeout(refreshTimer);
        refreshTimer = setTimeout(function () {
          ScrollTrigger.refresh();
          if (lenis) lenis.resize();
        }, 250);
      }
    }

    root.classList.add('fx-ready');
    scan();

    var raf = 0;
    new MutationObserver(function () {
      if (raf) return;
      raf = requestAnimationFrame(function () { raf = 0; scan(); });
    }).observe(d.querySelector('[data-testid="stApp"]') || d.body, { childList: true, subtree: true });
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


def page_title(text):
    """Pengganti st.title: judul muncul per kata saat di-scroll."""
    st.markdown(_title_html(text, 1, "fx-h1"), unsafe_allow_html=True)


def section_title(text):
    """Pengganti st.subheader untuk judul bagian."""
    st.markdown(_title_html(text, 2, "fx-h2"), unsafe_allow_html=True)


def render_hero(title, subtitle):
    st.markdown(
        '<div class="hero">'
        '<div class="hero-shape s1"></div><div class="hero-shape s2"></div><div class="hero-shape s3"></div>'
        '<div class="hero-inner">'
        f'{_title_html(title, 1, "fx-hero")}'
        f'<p>{escape(subtitle)}</p>'
        '<span class="hero-hint">Scroll untuk menjelajah</span>'
        '</div></div>',
        unsafe_allow_html=True,
    )


def render_cards(items):
    """items: list (judul, deskripsi). Kata pertama judul dipakai sebagai ikon."""
    cards = []
    for name, desc in items:
        icon, _, title = name.partition(" ")
        cards.append(
            '<div class="fx-card">'
            f'<div class="fx-ic">{escape(icon)}</div>'
            f'<div class="fx-card-t">{escape(title)}</div>'
            f'<div class="fx-card-d">{escape(desc)}</div>'
            '</div>'
        )
    st.markdown(f'<div class="fx-grid">{"".join(cards)}</div>', unsafe_allow_html=True)
