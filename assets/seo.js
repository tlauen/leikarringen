// Førehandsvising i den opne prototypen. Ingen lagring eller indekseringsendring.
document.querySelectorAll('[data-seo-editor]').forEach(editor => {
  const title=editor.querySelector('[data-seo-title]');
  const description=editor.querySelector('[data-seo-description]');
  function refresh() {
    editor.querySelector('[data-search-title]').textContent=title.value;
    editor.querySelector('[data-search-description]').textContent=description.value;
    editor.querySelector('[data-seo-title-count]').textContent=`${[...title.value].length} teikn · kort og konkret er eit godt utgangspunkt.`;
    editor.querySelector('[data-seo-description-count]').textContent=`${[...description.value].length} teikn · gi eit nyttig samandrag av sida.`;
  }
  title.addEventListener('input',refresh);
  description.addEventListener('input',refresh);
  refresh();
});
const seoFilter=document.querySelector('[data-seo-filter]');
if (seoFilter) {
  const records=[...document.querySelectorAll('[data-seo-record]')];
  seoFilter.addEventListener('input',()=>{
    const query=seoFilter.value.trim().toLocaleLowerCase('nn-NO');
    records.forEach(record=>{record.hidden=!record.textContent.toLocaleLowerCase('nn-NO').includes(query);});
    document.querySelector('[data-seo-count]').textContent=`${records.filter(record=>!record.hidden).length} av ${records.length} sider`;
  });
}
