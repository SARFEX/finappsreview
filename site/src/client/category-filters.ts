function normalize(value: string) {
  return value.normalize('NFKD').toLowerCase().replace(/[^\p{L}\p{N}]/gu, '');
}

export function initCategoryFilters() {
  const form = document.querySelector<HTMLFormElement>('#filters')!;
  const query = form.querySelector<HTMLInputElement>('[name=q]')!;
  const feature = form.querySelector<HTMLSelectElement>('[name=feature]')!;
  const selects = [...form.querySelectorAll('select')];
  const os = form.querySelector<HTMLInputElement>('[name=os]');
  const reset = form.querySelector<HTMLButtonElement>('[type=reset]')!;
  const count = form.querySelector<HTMLElement>('#shownCount')!;
  const empty = form.querySelector<HTMLElement>('.empty')!;
  const toggle = form.querySelector<HTMLButtonElement>('.toggle')!;
  const selected = toggle.querySelector('span')!;
  const tasks = form.querySelectorAll<HTMLButtonElement>('[data-task]');
  const cards = [...document.querySelectorAll<HTMLAnchorElement>('#appGrid .app-card')].map(card => {
    const data = card.dataset;
    const platforms = data.platforms!.split(' ');
    if (platforms.some(p => ['linux', 'windows', 'macos'].includes(p))) platforms.push('desktop');
    return {
      card,
      name: normalize(card.querySelector('.name')!.textContent ?? ''),
      feature: data.features!.split(' '),
      region: data.regions!.split('|'),
      platform: platforms,
      pricing: data.pricing,
      os: data.os === '1',
    };
  });

  function apply(save = true) {
    const state = Object.fromEntries(new FormData(form).entries());
    const search = normalize(query.value);
    let shown = 0;
    for (const item of cards) {
      const match = item.name.includes(search)
        && (!state.feature || item.feature.includes(String(state.feature)))
        && (!state.region || item.region.includes(String(state.region)))
        && (!state.platform || item.platform.includes(String(state.platform)))
        && (!state.pricing || item.pricing === state.pricing)
        && (!state.os || item.os);
      item.card.hidden = !match;
      if (match) shown++;
    }
    tasks.forEach(button => button.setAttribute('aria-pressed', String(button.dataset.task === feature.value)));
    const active = selects.filter(select => select.value).length;
    selected.textContent = active ? '(' + active + ')' : '';
    count.textContent = shown === cards.length ? shown + ' apps' : shown + ' of ' + cards.length + ' apps';
    empty.hidden = shown !== 0;
    const params = new URLSearchParams();
    for (const [key, value] of Object.entries(state)) if (value) params.set(key, String(value));
    reset.disabled = !params.size;
    // Keep selections on return from a profile. No new query URLs for crawlers.
    if (save) {
      const fragment = params.size ? '#filter?' + params : '';
      history.replaceState(history.state, '', location.pathname + location.search + fragment);
    }
  }

  function restore() {
    const params = new URLSearchParams(location.hash.startsWith('#filter?') ? location.hash.slice(8) : '');
    query.value = (params.get('q') || '').slice(0, query.maxLength);
    for (const select of selects) {
      select.value = params.get(select.name) ?? '';
      if (select.selectedIndex === -1) select.selectedIndex = 0;
    }
    if (os) os.checked = params.get('os') === '1';
    apply(false);
  }

  toggle.addEventListener('click', () => {
    toggle.setAttribute('aria-expanded', String(toggle.getAttribute('aria-expanded') !== 'true'));
  });
  form.addEventListener('input', () => apply());
  form.addEventListener('submit', event => event.preventDefault());
  // A native reset updates the inputs after the event and its microtasks.
  form.addEventListener('reset', () => setTimeout(() => { apply(); query.focus(); }, 0));
  tasks.forEach(button => button.addEventListener('click', () => {
    const key = button.dataset.task!;
    feature.value = feature.value === key ? '' : key;
    apply();
  }));
  window.addEventListener('hashchange', restore);
  restore();
  form.hidden = false;
}
