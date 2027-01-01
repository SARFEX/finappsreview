import apps from './apps.json';
import { CATEGORY_LABELS } from './categories';

// The directory counts include every profile shown on the destination page.
const byCategory = new Map<string, typeof apps>();
for (const app of apps) {
  const id = app.category || 'unknown';
  const list = byCategory.get(id);
  if (list) list.push(app);
  else byCategory.set(id, [app]);
}

export const categories = [...byCategory].map(([id, list]) => ({
  id,
  label: CATEGORY_LABELS[id] ?? id,
  list,
})).sort((a, b) => b.list.length - a.list.length);
