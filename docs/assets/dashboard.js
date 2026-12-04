(() => {
  function activate() {
    const search = document.getElementById('model-filter');
    if (!search || search.dataset.bound) return;
    search.dataset.bound = 'true';
    const cards = [...document.querySelectorAll('.model-card')];
    const count = document.getElementById('model-count');
    search.addEventListener('input', () => {
      const query = search.value.trim().toLowerCase();
      cards.forEach(card => { card.hidden = !card.textContent.toLowerCase().includes(query); });
      if (count) count.textContent = `${cards.filter(card => !card.hidden).length} of ${cards.length} models`;
    });
  }
  activate();
  if (typeof document$ !== 'undefined') document$.subscribe(activate);
  else document.addEventListener('DOMContentLoaded', activate);
})();
