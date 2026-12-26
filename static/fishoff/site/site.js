{
const $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)];

/* ---------- Pages: show the data-view that holds the #link's target ---------- */
const views = $$('[data-view]');
const go = first => {
  const el = document.getElementById(location.hash.slice(1)) || $('#home');
  const view = el.closest('[data-view]') || $('#home');
  views.forEach(v => { v.hidden = v !== view; });
  $$('#links a').forEach(a => a.getAttribute('href') === '#' + view.id ? a.setAttribute('aria-current', 'page') : a.removeAttribute('aria-current'));
  menu(false);
  if (el === view) { if (!first || location.hash) scrollTo(0, 0); } else el.scrollIntoView();
};
const menu = open => { $('#links').classList.toggle('open', open); $('#menu').setAttribute('aria-expanded', open); };
$('#menu').addEventListener('click', () => menu($('#menu').getAttribute('aria-expanded') !== 'true'));
addEventListener('hashchange', () => go());

/* ---------- Search boxes ---------- */
const filter = (box, items, note, what) => $(box).addEventListener('input', e => {
  const q = e.target.value.trim().toLowerCase();
  let n = 0;
  $$(items).forEach(i => { i.hidden = !!q && !i.textContent.toLowerCase().includes(q); if (!i.hidden) n++; });
  $$('.rules > div').forEach(d => { d.hidden = [...d.querySelectorAll('li')].every(l => l.hidden); });
  $(note).textContent = !q ? '' : n ? `${n} ${what}` : 'Nothing matches. Try another word.';
});
filter('#find', '.faqs details, .rules li', '#hits', 'matches');
filter('#who', '#board li', '#whohits', 'found');

/* ---------- Packing list, remembered on this device ---------- */
let packed = {};
try { packed = JSON.parse(localStorage.getItem('fishoff-pack')) || {}; } catch {}
$$('.pack input').forEach(b => {
  b.checked = !!packed[b.id];
  b.addEventListener('change', () => { packed[b.id] = b.checked; try { localStorage.setItem('fishoff-pack', JSON.stringify(packed)); } catch {} });
});

go(true);
}
