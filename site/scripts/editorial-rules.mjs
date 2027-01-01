import { parse, parseFragment } from 'parse5';
import pricing from '../../data-site/verified-pricing.json' with { type: 'json' };

// Offline snapshots. Check both billing switches on the vendor site before updating.
const copilot = pricing['copilot-money'];
const simplifi = pricing['quicken-simplifi'];
const invoice = pricing['invoice-home'];
const equivalent = (copilot.annualOffer / 12).toFixed(2);
const dateLabel = ref => new Date(ref.checked + 'T00:00:00Z').toLocaleDateString('en-US', {
  month: 'long', day: 'numeric', year: 'numeric', timeZone: 'UTC',
});
const usd = amount => '$' + amount;

export function checkFacts(apps) {
  const issues = [];
  const bySlug = new Map(apps.map(app => [app.slug, app]));
  for (const [slug, ref] of Object.entries(pricing)) {
    const app = bySlug.get(slug);
    const date = new Date(ref.checked + 'T00:00:00Z');
    if (ref.currency !== 'USD' || !Number.isFinite(date.getTime()) || !ref.source ||
        ![app?.pricingUrl, app?.appStoreUrl].includes(ref.source)) {
      issues.push(slug + ': проверьте валюту, дату и ссылку на тариф');
    }
  }
  const cp = bySlug.get('copilot-money')?.priceDetails ?? '';
  const pv = pricing['portfolio-visualizer'];
  const ct = pricing.cointracking;
  const rocket = pricing['rocket-money'];
  const required = {
    'portfolio-visualizer': ['annual billing', 'Basic costs ' + usd(pv.basicMonthlyBilledAnnually) + '/month',
      'Pro costs ' + usd(pv.proMonthlyBilledAnnually) + '/month'],
    cointracking: [usd(ct.starterAnnual) + '/year for Starter', usd(ct.proAnnual) + '/year for Pro'],
    'rocket-money': ['Premium+ costs ' + usd(rocket.premiumPlusMonthly) + '/month', 'bill negotiation'],
  };
  for (const [slug, terms] of Object.entries(required)) {
    const details = bySlug.get(slug)?.priceDetails ?? '';
    if (![...terms, dateLabel(pricing[slug])].every(term => details.includes(term))) {
      issues.push(slug + ': проверьте название тарифа, цену и период оплаты');
    }
  }
  if (!cp.includes(usd(copilot.monthly) + '/month') || !cp.includes(usd(copilot.annualOffer) + '/year') ||
      !cp.includes(dateLabel(copilot)) || !cp.includes(usd(copilot.annualRegular)) || !cp.includes(usd(equivalent))) {
    issues.push('copilot-money: сверить оба тарифа с проверкой от ' + copilot.checked);
  }
  const qu = bySlug.get('quicken-simplifi')?.priceDetails ?? '';
  if (!qu.includes(dateLabel(simplifi)) || !qu.includes(usd(simplifi.monthlyEquivalentBilledAnnually)) || !/bills? annually|billed annually/i.test(qu)) {
    issues.push('quicken-simplifi: проверьте цену и период оплаты');
  }
  const home = bySlug.get('invoice-home')?.priceDetails ?? '';
  if (!home.includes(usd(invoice.freeMonthlyInvoiceTotal) + ' in invoices per month')) {
    issues.push('invoice-home: проверьте месячный лимит суммы счетов');
  }
  for (const slug of ['copilot-money', 'quicken-simplifi', 'onbalance']) {
    const app = bySlug.get(slug);
    if (app?.multiUser !== 'shared' || !app.features?.includes('sharedAccess')) {
      issues.push(slug + ': совместный доступ должен совпадать в фактах и функциях');
    }
  }
  return issues;
}

// A price comparison must keep both billing periods and a link to the web offer.
// Check actual dollar amounts, so e.g. $180 cannot satisfy an expected $18.
export function checkCopilotPage(html, parts) {
  const values = new Set(parts.flatMap(part => part.match(/\$\d+(?:\.\d+)?/g) ?? []).map(v => Number(v.slice(1))));
  if (!values.has(copilot.monthly) || !values.has(copilot.annualOffer)) return 'Copilot: нужны обе проверенные цены';
  if (!html.includes('href="' + copilot.source + '"')) return 'Copilot: нет ссылки на веб-тарифы';
}

// A monthly charge followed by an annual alternative is not an annual equivalent.
// Check the pair even if the corresponding product name only appears in a heading.
const billingPair = /\$([\d.]+)\s*(?:\/\s*mo(?:nth)?\b|per month|monthly|a month)\b(?: billed monthly)?(?:\s*\([^)]{1,40}\))?,?\s+or\s+(?:a promotional )?\$([\d.]+)\s*(?:\/year|per year|billed yearly|annually)\b/gi;
const serviceCopy = /\ball-index\.json\b|\bin (?:this|the current) (?:research session|session|run|research)\b|\bautomated fetches\b|\bpre-score\b/i;
const absent = /\b(?:are|is) (?:not (?:listed )?in|missing from|absent from) (?:the |our )?(?:catalog['’]s )?(?:database|catalog)\b/i;

export function editorialCheck(apps, today = new Date().toISOString().slice(0, 10)) {
  const catalogNames = apps.map(app => app.name.toLowerCase());
  return (input, slug = '') => {
    const text = input.replace(/\s+/g, ' ').trim();
    if (serviceCopy.test(text)) return 'служебный текст';
    const size = text.match(/\b([\d,]+) records\b/i);
    if (size && /\bcatalog\b/i.test(text) && Number(size[1].replaceAll(',', '')) !== apps.length) {
      return 'устаревший размер каталога';
    }
    const missing = text.match(absent);
    if (missing) {
      const prefix = ' ' + text.slice(0, missing.index).split(/[.!?;]/).pop().toLowerCase().replace(/[,()]/g, ' ') + ' ';
      const known = catalogNames.find(name => prefix.includes(' ' + name + ' '));
      if (known) return 'приложение уже есть в каталоге: ' + known;
    }
    const offer = text.match(/\boffer (?:recorded as )?(?:valid )?through ([a-z]+ \d{1,2}, \d{4})\b/i);
    if (offer && Date.parse(offer[1] + ' UTC') < Date.parse(today)) return 'истёкшее предложение';

    const cp = slug === 'copilot-money' || /\bcopilot\b/i.test(text);
    if (cp && /\b(?:household|sharing|shared access)\b.{0,60}coming soon/i.test(text)) {
      return 'Copilot for Households уже доступен';
    }
    for (const match of text.matchAll(billingPair)) {
      const [, month, year] = match;
      const prefix = text.slice(0, match.index);
      // A comparison can quote different rates on the same line.
      const named = /\bcopilot(?: money)?(?:['’]s)? (?:costs?|charges|is|web offer is|offers one plan at) $/i.test(prefix);
      const oldPair = Number(month) === Math.round(copilot.annualOffer / 12) && Number(year) === copilot.annualOffer;
      const direct = slug === 'copilot-money' && /(?:^|(?:pricing|offer|price) is |members at )$/i.test(prefix);
      if ((oldPair && (cp || !slug)) ||
          ((named || direct) && (Number(month) !== copilot.monthly || Number(year) !== copilot.annualOffer))) {
        return 'Copilot: неверная пара тарифов';
      }
    }
    if (cp && /\$9(?:\.00)?\s*(?:\/\s*mo(?:nth)?\b|per month|monthly|a month)/i.test(text) &&
        !/(?:equivalent|about|approximately) \$9\b|\$9\/month billed annually/i.test(text)) {
      return 'Copilot: не путайте помесячную цену и эквивалент годовой подписки';
    }
    if (slug === 'onbalance' || /\bonbalance\b/i.test(text)) {
      if (/\bno (?:shared access|multi-?user|sharing|family sharing)\b|\blacks shared access\b/i.test(text)) {
        return 'onbalance: устаревшие сведения о совместном доступе';
      }
      if (/\b(?:offline CSV export|supports CSV export|exports? (?:directly )?(?:as|to) CSV|praised for .{0,80}CSV export)\b/i.test(text)) {
        return 'onbalance: неподтверждённое утверждение об экспорте CSV';
      }
    }
    if ((slug === 'invoice-home' || /\binvoice home\b/i.test(text)) && /\b10 (?:invoices|accounts)\s*(?:\/|per )month/i.test(text)) {
      return 'Invoice Home: лимит относится к сумме счетов';
    }
  };
}

// Keep text split by product card, while joining text across inline links/emphasis.
// Attributed user quotations can describe previous releases. Check editorial summaries.
export function pageCopy(html) {
  const parts = [];
  const visible = [];
  const structured = [];
  const plain = node => node.nodeName === '#text' ? node.value : (node.childNodes ?? []).map(plain).join('');
  const normalize = text => text.replace(/\s+/g, ' ').trim();

  function visit(node) {
    if (node.nodeName === '#text') return node.value;
    const attr = name => node.attrs?.find(a => a.name === name)?.value;
    if (node.tagName === 'meta' && /description|:title/.test(attr('name') || attr('property'))) {
      parts.push(attr('content') || '');
    }
    if (node.tagName === 'script') {
      if (attr('type') === 'application/ld+json') {
        JSON.parse(node.childNodes[0]?.value || '', (_, value) => {
          if (typeof value === 'string') parts.push(value);
          if (value?.['@type'] === 'FAQPage') {
            for (const q of value.mainEntity) {
              // JSON-LD embeds absolute links, whereas visible links can be relative.
              const answer = plain(parseFragment(q.acceptedAnswer.text));
              structured.push([normalize(q.name), normalize(answer)]);
            }
          }
          return value;
        });
      }
      return '';
    }
    if (['style', 'blockquote', 'svg'].includes(node.tagName)) return '';
    if (node.tagName === 'div' && attr('class')?.split(/\s+/).includes('faq-item')) {
      const field = tag => {
        const element = node.childNodes.find(child => child.tagName === tag);
        if (!element) throw new Error('В блоке FAQ отсутствует ' + tag);
        return normalize(plain(element));
      };
      visible.push([field('h3'), field('p')]);
    }
    const text = (node.childNodes || []).map(visit).join('');
    if (/^(?:title|p|li|td|th|article|section|div|h[1-6]|dd|dt|body)$/.test(node.tagName) ||
        (node.tagName === 'a' && /\bcard\b/.test(attr('class')))) {
      if (text.trim()) parts.push(text);
      return ' ';
    }
    return text;
  }
  visit(parse(html));
  if (JSON.stringify(visible) !== JSON.stringify(structured)) {
    throw new Error('Видимые вопросы и ответы расходятся с FAQPage JSON-LD');
  }
  return parts;
}
