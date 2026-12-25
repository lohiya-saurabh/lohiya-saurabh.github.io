/* Elastic lines. Each letter's width is measured once at five stops. For a pointer position, every
   letter gets a width that peaks under the pointer, and the rest squeeze so the line still fills the page. */
const still = matchMedia('(prefers-reduced-motion:reduce)');
const STOPS = [50, 75, 100, 125, 150];
const clamp = (v, a, b) => Math.min(b, Math.max(a, v));

function elastic(el) {
  const lines = [...el.querySelectorAll('.l')].map(node => {
    const letters = [...node.textContent].map(c => Object.assign(document.createElement('i'), { textContent: c }));
    node.replaceChildren(...letters);
    return { node, letters };
  });
  const size = () => parseFloat(getComputedStyle(el).fontSize);
  const fs = size();
  for (const l of lines) {
    l.w = l.letters.map(() => []);
    for (const s of STOPS) {
      l.letters.forEach(e => e.style.fontStretch = s + '%');
      l.letters.forEach((e, i) => l.w[i].push(e.getBoundingClientRect().width / fs));
    }
  }
  const wide = (t, s) => { const p = clamp((s - 50) / 25, 0, 4), i = Math.min(3, p | 0); return t[i] + (t[i + 1] - t[i]) * (p - i); };

  function set(x, amp) {
    const room = (el.clientWidth - 1) / size();
    for (const l of lines) {
      const n = l.letters.length;
      const bump = l.letters.map((_, i) => { const d = (i + .5) / n - x; return amp * Math.exp(-d * d / .045); });
      let lo = -90, hi = 150;
      for (let k = 0; k < 16; k++) {
        const mid = (lo + hi) / 2;
        const sum = bump.reduce((a, b, i) => a + wide(l.w[i], clamp(mid + b, 50, 150)), 0);
        if (sum > room) hi = mid; else lo = mid;
      }
      l.letters.forEach((e, i) => e.style.fontStretch = clamp(lo + bump[i], 50, 150).toFixed(1) + '%');
    }
  }

  const REST = { x: .16, a: 48 };
  if (still.matches) {
    set(REST.x, REST.a);
    new ResizeObserver(() => set(REST.x, REST.a)).observe(el);
    return el.classList.add('on');
  }

  let x = 1.25, a = 90, tx = REST.x, ta = REST.a, v = 0, run = 0, held = false;
  const step = () => {
    v = (v + (tx - x) * .035) * .8; x += v; a += (ta - a) * .07;
    set(x, a);
    run = Math.abs(tx - x) + Math.abs(v) > .0008 || Math.abs(ta - a) > .3 ? requestAnimationFrame(step) : 0;
  };
  const go = () => { run ||= requestAnimationFrame(step); };
  set(x, a); el.classList.add('on'); go();
  el.addEventListener('pointermove', e => { const r = el.getBoundingClientRect(); held = true; tx = (e.clientX - r.left) / r.width; ta = 90; go(); });
  const rest = () => { held = false; ta = REST.a; follow(); };
  el.addEventListener('pointerleave', rest); el.addEventListener('pointercancel', rest);
  /* Without a pointer on it, the wide spot travels with the scroll, so touch gets it too */
  const follow = () => {
    if (held) return;
    const r = el.getBoundingClientRect(), seen = r.bottom > 0 && r.top < innerHeight;
    if (!seen) return;
    const start = Math.min(r.top + scrollY, innerHeight), p = clamp((start - r.top) / (r.height + start), 0, 1);
    tx = REST.x + p * .9; go();
  };
  addEventListener('scroll', follow, { passive: true });
  new ResizeObserver(() => set(x, a)).observe(el);
}
document.fonts.load('850 20px Anybody').then(() => document.querySelectorAll('.el').forEach(elastic));

/* cve-triagent: the real scoring table, version as documented in the README */
const ex = document.querySelector('#explore form');
if (ex) {
  const $ = s => document.querySelector(s), out = $('#score');
  const draw = () => {
    const f = new FormData(ex), sev = +f.get('cvss') * 3, e = +f.get('exp'), r = +f.get('rea'), x = +f.get('sur');
    const total = Math.round((sev + e + r + x) * 10) / 10;
    let band = total >= 80 ? 0 : total >= 60 ? 1 : total >= 35 ? 2 : 3, floor = false;
    if (e === 30 && band > 1) { band = 1; floor = true; }
    const [name, colour] = [['Critical', '--red'], ['High', '--orange'], ['Medium', '--yellow'], ['Low', '--sky']][band];
    $('#cv').value = (+f.get('cvss')).toFixed(1);
    out.textContent = total.toFixed(1);
    out.style.setProperty('--s', 50 + total * .28 + '%');
    $('#band').textContent = `${name}, out of 100.` + (floor ? ' Raised, because it is being exploited now.' : '');
    $('#explore').style.setProperty('--bg', `var(${colour})`);
    [[sev, 30], [e, 30], [r, 20], [x, 20]].forEach(([p, m], i) => {
      const n = $('.parts').children[i];
      n.querySelector('i').style.setProperty('--v', p / m * 100 + '%');
      n.querySelector('span').textContent = `${Math.round(p * 10) / 10} of ${m}`;
    });
  };
  ex.addEventListener('input', draw); ex.addEventListener('submit', e => e.preventDefault()); draw();
}

/* TenderPulse: the confidence rules */
const ck = document.querySelector('#check form');
if (ck) {
  const s = document.querySelector('#conf'), t = document.querySelector('#route');
  const draw = () => {
    const n = [...ck.querySelectorAll(':checked')].reduce((a, i) => a - i.value, 100);
    s.textContent = (n / 100).toFixed(2); s.style.setProperty('--s', 50 + n * .32 + '%');
    t.textContent = n >= 95 ? 'Accepted. No sign of a mistake was found.' : n >= 80 ? 'A reviewer verifies it.' : 'A person must review it.';
  };
  ck.addEventListener('change', draw); draw();
}
const wipe = document.querySelector('#wipe');
if (wipe) wipe.addEventListener('input', () => wipe.closest('figure').querySelector('.wipe').style.setProperty('--x', `calc(11px + (100% - 22px) * ${wipe.value / 100})`));

/* Opening a project. New-tab clicks and reduced motion keep the plain link. */
const clear = () => document.querySelectorAll('.fill').forEach(f => f.remove());
for (const a of document.querySelectorAll('.world,.next')) a.addEventListener('click', e => {
  if (still.matches || e.button || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
  e.preventDefault(); clear();
  const r = a.getBoundingClientRect(), f = document.createElement('div');
  f.className = 'fill'; f.style.background = getComputedStyle(a).backgroundColor;
  document.body.append(f);
  const from = `inset(${clamp(r.top, 0, innerHeight)}px 0 ${clamp(innerHeight - r.bottom, 0, innerHeight)}px)`;
  const fade = f.animate([{ clipPath: from, opacity: 0 }, { clipPath: from, opacity: 1, offset: .35 }, { clipPath: 'inset(0px 0 0px)', opacity: 1 }], { duration: 420, easing: 'cubic-bezier(.4,0,.1,1)', fill: 'forwards' });
  const leave = () => { location.href = a.href; };
  fade.finished.then(leave, leave);
});
addEventListener('pageshow', e => { if (e.persisted) clear(); });
