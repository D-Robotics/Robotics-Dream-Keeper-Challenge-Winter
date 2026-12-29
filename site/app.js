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

// Mark the current phase from today's date in AoE, UTC-12 (?date=YYYY-MM-DD previews another day)
const asked = new URLSearchParams(location.search).get('date');
const today = /^\d{4}-\d\d-\d\d$/.test(asked || '') ? asked
  : new Date(Date.now() - 12 * 3600e3).toISOString().slice(0, 10);
// Show & Tell has no fixed date yet, so its entry carries no data-from/data-to
let heading = 'Next: Show & Tell in late January (tentative)';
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
