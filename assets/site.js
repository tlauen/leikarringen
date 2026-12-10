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

// Opne berre den eksterne spelaren brukaren sjølv vel.
document.querySelectorAll('[data-load-media]').forEach(button => {
  button.addEventListener('click', () => {
    const container = button.closest('[data-provider]');
    const frame = document.createElement('iframe');
    if (container.dataset.provider === 'youtube') {
      frame.src = `https://www.youtube-nocookie.com/embed/${container.dataset.media}`;
      frame.title = 'Film frå Leikarringen på YouTube';
      frame.allowFullscreen = true;
    } else {
      frame.src = `https://w.soundcloud.com/player/?url=${encodeURIComponent(container.dataset.media)}&auto_play=false`;
      frame.title = button.textContent.trim();
    }
    frame.allow = 'autoplay; encrypted-media; fullscreen';
    container.replaceChildren(frame);
  }, {once: true});
});

const documentFilter = document.querySelector('[data-document-filter]');
documentFilter?.addEventListener('change', () => {
  document.querySelectorAll('[data-document-year]').forEach(section => {
    section.hidden = documentFilter.value !== 'alle' && section.dataset.documentYear !== documentFilter.value;
  });
});

const songFilter = document.querySelector('[data-song-filter]');
songFilter?.addEventListener('input', () => {
  const query = songFilter.value.trim().toLowerCase();
  const songs = [...document.querySelectorAll('[data-song-search]')];
  songs.forEach(song => { song.hidden = !song.dataset.songSearch.includes(query); });
  document.querySelector('[data-song-empty]').hidden = songs.some(song => !song.hidden);
});
