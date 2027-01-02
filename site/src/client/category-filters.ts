export function normalizeName(value: string) {
  return value.normalize('NFKD').toLowerCase().replace(/[^\p{L}\p{N}]/gu, '');
}

const groups = ['feature', 'platform', 'region', 'pricing', 'os'] as const;
type Group = typeof groups[number];
type Row = { name: string } & Record<Group, string[]>;
type Filters = Partial<Record<Group | 'q', string>>;

export function filterApps<T extends Row>(rows: T[], state: Filters) {
  const search = normalizeName(state.q ?? '');
  const counts = new Map(groups.map(key => [key, new Map<string, number>()]));
  const matches = new Set<T>();
  for (const row of rows) {
    if (!row.name.includes(search)) continue;
    // The count for a choice answers "what if I switch this one filter?"
    // A row missing two conditions cannot be reached with a single switch.
    const missing = groups.filter(key => state[key] && !row[key].includes(state[key]!));
    if (missing.length > 1) continue;
    if (missing.length === 0) matches.add(row);
    for (const key of missing.length ? missing : groups) {
      const group = counts.get(key)!;
      for (const value of row[key]) group.set(value, (group.get(value) ?? 0) + 1);
    }
  }
  return { matches, countFor: (key: Group, value: string) => counts.get(key)!.get(value) ?? 0 };
}

function readCard(card: HTMLAnchorElement) {
  const data = card.dataset;
  const platforms = data.platforms!.split(' ');
  if (platforms.some(p => ['linux', 'windows', 'macos'].includes(p))) platforms.push('desktop');
  const tags = card.querySelectorAll<HTMLElement>('[data-feature]');
  const secondary = tags[1];
  const initial = secondary?.dataset.feature;
  return {
    card,
    name: normalizeName(card.querySelector('.name')!.textContent ?? ''),
    feature: data.features!.split(' ').filter(Boolean),
    region: [...new Set(data.regions!.split('|'))],
    platform: platforms,
    pricing: [data.pricing!],
    os: data.os === '1' ? ['1'] : [],
    highlight(selected: string, labels: Map<string, string>) {
      if (!secondary) return;
      const key = selected && selected !== tags[0].dataset.feature ? selected : initial!;
      if (secondary.dataset.feature === key) return;
      secondary.dataset.feature = key;
      secondary.textContent = labels.get(key)!;
    },
  };
}

export function initCategoryFilters() {
  const form = document.querySelector<HTMLFormElement>('#filters')!;
  const query = form.querySelector<HTMLInputElement>('[name=q]')!;
  const feature = form.querySelector<HTMLSelectElement>('[name=feature]')!;
  const selects = [...form.querySelectorAll('select')];
  const options = selects.flatMap(select => [...select.options].filter(o => o.value)
    .map(option => ({ key: select.name as Group, option, label: option.dataset.label! })));
  const featureLabels = new Map(options.filter(o => o.key === 'feature').map(o => [o.option.value, o.label]));
  const os = form.querySelector<HTMLInputElement>('[name=os]');
  const reset = form.querySelector<HTMLButtonElement>('[type=reset]')!;
  const count = form.querySelector<HTMLElement>('#shownCount')!;
  const empty = form.querySelector<HTMLElement>('.empty')!;
  const toggle = form.querySelector<HTMLButtonElement>('.toggle')!;
  const selected = toggle.querySelector('span')!;
  const tasks = form.querySelectorAll<HTMLButtonElement>('[data-task]');
  const cards = [...document.querySelectorAll<HTMLAnchorElement>('#appGrid .app-card')].map(readCard);

  function apply(save = true) {
    const params = new URLSearchParams();
    for (const [key, value] of new FormData(form)) if (value) params.set(key, String(value));
    const { matches, countFor } = filterApps(cards, Object.fromEntries(params));
    for (const item of cards) {
      const visible = matches.has(item);
      item.card.hidden = !visible;
      if (visible) item.highlight(feature.value, featureLabels);
    }
    for (const { key, option, label } of options) {
      const n = countFor(key, option.value);
      const text = label + ' (' + n + ')';
      if (option.textContent !== text) option.textContent = text;
    }
    tasks.forEach(button => {
      const key = button.dataset.task!;
      button.setAttribute('aria-pressed', String(key === feature.value));
      button.querySelector('span')!.textContent = String(countFor('feature', key));
    });
    if (os) os.nextElementSibling!.textContent = 'Open source (' + countFor('os', '1') + ')';
    const active = selects.filter(select => select.value).length;
    selected.textContent = active ? '(' + active + ')' : '';
    const shown = matches.size;
    count.textContent = shown === cards.length ? shown + ' apps' : shown + ' of ' + cards.length + ' apps';
    empty.hidden = shown !== 0;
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
  form.inert = false;
}
