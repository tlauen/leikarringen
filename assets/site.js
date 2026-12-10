// Kalenderen er ferdig bygd i HTML. JavaScript avgrensar berre kva som blir vist.
const groupFilter = document.querySelector('[data-group-filter]');
const monthFilter = document.querySelector('[data-month-filter]');
function filterCalendar() {
  const group = groupFilter?.value ?? 'alle';
  const month = monthFilter?.value ?? 'alle';
  const events = [...document.querySelectorAll('[data-event]')];
  events.forEach(event => {
    event.hidden = (group !== 'alle' && event.dataset.group !== group)
      || (month !== 'alle' && event.dataset.month !== month);
  });
  document.querySelectorAll('.calendar-month').forEach(section => {
    section.hidden = ![...section.querySelectorAll('[data-event]')].some(event => !event.hidden);
  });
  const count = events.filter(event => !event.hidden).length;
  const output = document.querySelector('[data-count]');
  if (output) output.textContent = `Viser ${count} ${count === 1 ? 'oppføring' : 'oppføringar'}`;
  const empty = document.querySelector('[data-calendar-empty]');
  if (empty) empty.hidden = count !== 0;
}
groupFilter?.addEventListener('change', filterCalendar);
monthFilter?.addEventListener('change', filterCalendar);
