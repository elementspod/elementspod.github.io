{
  // Once Ticket Tailor's code is pasted in, switch the page from "coming soon" to "on sale".
  if (document.querySelector('#ticket-tailor').children.length) {
    document.querySelectorAll('[data-pre]').forEach(el => { el.hidden = true; });
    document.querySelectorAll('[data-buy]').forEach(a => { a.textContent = 'Buy tickets'; a.href = '#tickets'; });
  }

  // Until the signup form has a real address, say so instead of pretending it worked.
  const form = document.querySelector('#signup-form');
  form.addEventListener('submit', e => {
    if (form.getAttribute('action')) return;
    e.preventDefault();
    document.querySelector('#signup-status').textContent =
      'This is a draft, so sign-up isn’t connected yet and your address wasn’t saved.';
  });
}
