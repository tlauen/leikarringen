const groupFilter = document.querySelector('[data-editor-group-filter]');
if (groupFilter) {
  const rows = [...document.querySelectorAll('[data-editor-group]')];
  const count = document.querySelector('[data-editor-count]');
  groupFilter.addEventListener('change', () => {
    rows.forEach(row => {
      row.hidden = groupFilter.value !== 'alle' && row.dataset.editorGroup !== groupFilter.value;
    });
    const visible = rows.filter(row => !row.hidden).length;
    count.textContent = `Viser ${visible} av ${rows.length} oppføringar`;
  });
}
