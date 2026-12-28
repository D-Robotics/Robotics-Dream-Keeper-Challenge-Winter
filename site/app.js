// Stage filter
const filter = document.querySelector('.filter');
const buttons = [...filter.querySelectorAll('button')];
filter.hidden = false;
filter.addEventListener('click', (event) => {
  const chosen = event.target.closest('button');
  if (!chosen) return;
  for (const b of buttons) b.setAttribute('aria-pressed', String(b === chosen));
  for (const card of document.querySelectorAll('#projects .card')) {
    card.hidden = Boolean(chosen.dataset.stage) && card.dataset.stage !== chosen.dataset.stage;
  }
});

// Mark the current phase from the visitor's date (?date=YYYY-MM-DD previews another day)
const asked = new URLSearchParams(location.search).get('date');
const d = new Date();
const today = /^\d{4}-\d\d-\d\d$/.test(asked || '') ? asked
  : [d.getFullYear(), String(d.getMonth() + 1).padStart(2, '0'), String(d.getDate()).padStart(2, '0')].join('-');
let heading = today > '2027-01-14' ? 'The 2026 Winter season has finished' : 'Next: Show & Tell on January 14';
if (today === '2026-12-29') heading = 'Next: judging starts December 30';
for (const li of document.querySelectorAll('.dates li')) {
  const { from, to, now } = li.dataset;
  if (today > to) li.className = 'done';
  else if (today >= from) {
    li.className = 'now';
    li.setAttribute('aria-current', 'step');
    heading = now;
  }
}
if (today < '2026-09-30') heading = 'Registration opens September 30';
document.getElementById('now').textContent = heading;
