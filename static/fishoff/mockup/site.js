{
const $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)];
const esc = s => String(s).replace(/[&<>"']/g, c => `&#${c.charCodeAt(0)};`);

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

/* ---------- Email signup: honest until it has a real address ---------- */
$$('.signup').forEach(f => f.addEventListener('submit', e => {
  if (f.getAttribute('action')) return;
  e.preventDefault();
  f.querySelector('[role=status]').textContent = 'This is a mock-up, so your address wasn’t saved.';
}));

const copy = async (text, note) => {
  try { await navigator.clipboard.writeText(text); note.textContent = 'Copied'; }
  catch { note.textContent = 'Couldn’t copy. Select the text instead.'; }
};

/* ---------- Request a change ---------- */
$$('.chips button').forEach(b => b.addEventListener('click', () => { $('#what').value = b.textContent; $('#what').focus(); }));
$('#ask').addEventListener('submit', e => {
  e.preventDefault();
  $('#asktext').textContent = `Website change: ${$('#what').value.trim()}\nWhen: ${$('#when').value}`;
  $('#askout').hidden = false; $('#copied').textContent = '';
});
$('#copyask').addEventListener('click', () => copy($('#asktext').textContent, $('#copied')));

/* ---------- Practice checkout. Placeholder prices: edit here ---------- */
const KINDS = [
  { id: 'adult', name: 'Angler', note: 'Early bird. Goes to $100 after the deadline.', price: 70, was: 100 },
  { id: 'kid', name: 'Kid, 15 and under', note: 'Fishing with a parent or guardian.', price: 50 },
  { id: 'second', name: 'Second hole', note: 'One extra hole per angler. Two chances to win.', price: 50 },
  { id: 'visitor', name: 'Visitor pass', note: 'Come and watch. All of it goes to St.Amant.', price: 10 },
];
const FRIEND_OFF = 10, GIFT = 5, MY_CODE = 'FISH-SAMPLE';
const S = { step: 0, n: { adult: 1, kid: 0, second: 0, visitor: 0 }, names: {}, email: '', code: '', gift: false, agree: false };
const anglers = () => S.n.adult + S.n.kid;
const max = id => id === 'second' ? anglers() : id === 'kid' && !S.n.adult ? 0 : 10;
const off = () => S.code.trim() && S.n.adult ? FRIEND_OFF : 0;
const total = () => KINDS.reduce((t, k) => t + k.price * S.n[k.id], 0) - off() + (S.gift ? GIFT : 0);
const count = () => Object.values(S.n).reduce((a, b) => a + b, 0);
const money = v => '$' + v.toLocaleString('en-CA');

const summary = () => {
  $('#sum').innerHTML = `<h2>Your order</h2><ul>${KINDS.filter(k => S.n[k.id]).map(k => `<li><span>${S.n[k.id]} × ${k.name}</span><b>${money(k.price * S.n[k.id])}</b></li>`).join('') || '<li>Nothing yet</li>'}
    ${off() ? `<li><span>Friend code</span><b>−${money(off())}</b></li>` : ''}${S.gift ? `<li><span>Gift to St.Amant</span><b>${money(GIFT)}</b></li>` : ''}</ul>
    <p class="tot"><span>Total</span><b>${money(total())}</b></p><p class="small">Taxes and fees, if any, depend on the ticket service.</p>`;
};
const people = () => [...Array(S.n.adult)].map((_, i) => ['a' + i, `Angler ${i + 1}`]).concat([...Array(S.n.kid)].map((_, i) => ['k' + i, `Kid ${i + 1}`]));

const panes = [
  () => `<h2>How many?</h2><ul class="kinds">${KINDS.map(k => `<li><div><h3>${k.name}</h3><p>${k.note}</p></div><b>${money(k.price)}${k.was ? `<s>${money(k.was)}</s>` : ''}</b>
    <div class="qty"><button type="button" data-q="${k.id}" data-d="-1" aria-label="Remove one ${k.name}" ${S.n[k.id] ? '' : 'disabled'}>−</button><output aria-label="${k.name} count">${S.n[k.id]}</output><button type="button" data-q="${k.id}" data-d="1" aria-label="Add one ${k.name}" ${S.n[k.id] < max(k.id) ? '' : 'disabled'}>+</button></div></li>`).join('')}</ul>
    <div class="nav"><button class="btn" data-go="1" ${count() ? '' : 'disabled'}>Next: your details</button></div>`,
  () => `<form id="details"><h2>Who’s coming?</h2>${people().map(([id, l]) => `<label for="${id}">${l}, full name</label><input id="${id}" data-name="${id}" value="${esc(S.names[id] || '')}" placeholder="As it should appear on the tag" required>`).join('')}
    <label for="mail">Email for the tickets</label><input id="mail" type="email" value="${esc(S.email)}" placeholder="Make one up, it isn’t sent" required>
    <label for="code">Friend’s code, if you have one</label><input id="code" value="${esc(S.code)}" placeholder="Any word works in this mock-up" ${S.n.adult ? '' : 'disabled'}>
    <label class="tick" for="gift"><input type="checkbox" id="gift" ${S.gift ? 'checked' : ''}>Add ${money(GIFT)} for St.Amant</label>
    ${anglers() ? `<label class="tick" for="agree"><input type="checkbox" id="agree" required ${S.agree ? 'checked' : ''}>Everyone has read the rules, and tickets aren’t refundable</label>` : ''}
    <div class="nav"><button type="button" class="line" data-go="0">Back</button><button class="btn">Next: payment</button></div></form>`,
  () => `<h2>Payment</h2><p class="payhere">The card form from the ticket service goes here. Eventbrite, Ticket Tailor and a checkout of our own would each look a bit different at this step. <em class="todo">Which service?</em></p><p>Whichever it is, card details go straight to the payment company and never touch this site.</p>
    <div class="nav"><button type="button" class="line" data-go="1">Back</button><button class="btn" data-go="3">Pretend to pay ${money(total())}</button></div>`,
  () => {
    const t = people().map(([id, l]) => [S.names[id] || l, id[0] === 'k' ? 'Kid' : 'Angler']);
    for (let i = 0; i < S.n.second; i++) t.push([t[i] ? t[i][0] : '', 'Second hole']);
    for (let i = 0; i < S.n.visitor; i++) t.push(['Visitor ' + (i + 1), 'Visitor pass']);
    const msg = `I’m fishing the Falcon Lake Winter Fish-Off on March 13. Use my code ${MY_CODE} for ${money(FRIEND_OFF)} off your ticket.`;
    return `<h2>See you on the ice</h2><p>This is what people would get by email.</p><ul class="passes">${t.map(([n, k]) => `<li><img src="img/badge.png" alt="" width="640" height="614"><div><h3>${esc(n)}</h3><p>${k}<br>Saturday, March 13, 2027. Gates 9 am, lines in 11 am</p></div><span>${k === 'Visitor pass' ? 'Watching only' : 'Hole claim tag'}<b>SAMPLE</b></span></li>`).join('')}</ul>
    <div class="share"><h3>Now bring a friend</h3><p id="msg">${msg}</p><button type="button" class="btn" id="copymsg">Copy the message</button> <span role="status" id="msgok"></span></div>
    <div class="nav"><button type="button" class="line" data-go="0">Start over</button></div>`;
  },
];
const draw = focus => {
  $('#pane').innerHTML = panes[S.step](); summary();
  $$('#prog li').forEach((l, i) => { l.className = i < S.step ? 'did' : ''; i === S.step ? l.setAttribute('aria-current', 'step') : l.removeAttribute('aria-current'); });
  if (focus) { $('#pane').focus({ preventScroll: true }); $('#shop').scrollIntoView(); }
};
$('#pane').addEventListener('click', e => {
  const b = e.target.closest('button'); if (!b) return;
  if (b.dataset.q) {
    const { q, d } = b.dataset;
    S.n[q] = Math.max(0, Math.min(max(q), S.n[q] + +d));
    if (!S.n.adult) S.n.kid = 0;
    S.n.second = Math.min(S.n.second, anglers());
    draw();
    const same = $(`[data-q="${q}"][data-d="${d}"]`); (same.disabled ? $(`[data-q="${q}"]:not(:disabled)`) : same)?.focus();
  } else if (b.id === 'copymsg') copy($('#msg').textContent, $('#msgok'));
  else if (b.dataset.go) { S.step = +b.dataset.go; draw(true); }
});
$('#pane').addEventListener('input', e => {
  const t = e.target;
  if (t.dataset.name) S.names[t.dataset.name] = t.value;
  else if (t.id === 'mail') S.email = t.value;
  else if (t.id === 'code') S.code = t.value;
  else if (t.id === 'gift') S.gift = t.checked;
  else if (t.id === 'agree') S.agree = t.checked;
  summary();
});
$('#pane').addEventListener('submit', e => { e.preventDefault(); S.step = 2; draw(true); });
draw();
go(true);
}
