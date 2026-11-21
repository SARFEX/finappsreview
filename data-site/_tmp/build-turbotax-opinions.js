const fs = require('fs');

const rawPath = 'D:/Projects/finance-apps-directory/data-site/opinions-raw/turbotax.json';
const outPath = 'D:/Projects/finance-apps-directory/data-site/opinions/turbotax.json';

const raw = JSON.parse(fs.readFileSync(rawPath, 'utf8'));
if (!Array.isArray(raw)) throw new Error('raw is not an array');
if (raw.length === 0) throw new Error('raw is empty');
for (const o of raw) {
  for (const k of ['platform', 'url', 'quote', 'sentiment']) {
    if (typeof o[k] !== 'string' || o[k].length === 0) throw new Error('missing field ' + k);
  }
}

const result = {
  slug: 'turbotax',
  name: 'TurboTax',
  opinions: raw,
  pros: [
    {
      text: 'Простой и интуитивный интерфейс: декларацию легко заполнить самостоятельно, без головной боли',
      support: 3
    },
    {
      text: 'Многолетняя лояльность: пользователи годами возвращаются к сервису и остаются им довольны',
      support: 2
    },
    {
      text: 'Позволяет подать бизнес-декларацию без найма налогового специалиста',
      support: 1
    },
    {
      text: 'Сервис Audit Defense берёт на себя общение с IRS и полностью решает вопрос проверки',
      support: 1
    }
  ],
  cons: [
    {
      text: 'Завышенная цена: пользователи называют сервис «безумно дорогим», а ценообразование — «хищническим»',
      support: 3
    },
    {
      text: 'Навязчивые допродажи: премиум-защиту от аудита называют бесполезной, а Full Service списывает деньги с карты сразу',
      support: 2
    },
    {
      text: 'Проигрывает по цене дешёвым аналогам вроде FreeTaxUSA при том же удобстве — их прямо советуют вместо TurboTax',
      support: 2
    },
    {
      text: 'Потеря доступа к уже заполненной декларации при переходе на платный Full Service',
      support: 1
    },
    {
      text: 'При проблеме поддержка «отфутболивает» и не помогает её исправить',
      support: 1
    }
  ],
  verdict: 'В отзывах TurboTax хвалят прежде всего за простой и интуитивный интерфейс — «нереально легко», «чрезвычайно интуитивно» — и за то, что он позволяет самостоятельно подать даже бизнес-декларацию, не нанимая налогового специалиста; часть пользователей пользуется им годами и остаётся довольна, а один пользователь отлично вспоминает сервис Audit Defense, который взял на себя всё общение с IRS при проверке. Главные жалобы — цена («безумно дорогой», «хищнические цены», «дерёт деньги за каждый доллар») и навязчивые допродажи: премиум-защиту от аудита называют бесполезной и чрезмерно навязчивой, а переход на Full Service описывают как мгновенное списание $150 с карты с потерей доступа к уже заполненной декларации. Встречаются и жалобы на поддержку, которая вместо исправления проблемы «даёт отфутболить». По опыту пользователей TurboTax подходит тем, кто ценит простоту и готов платить за неё; при этом несколько человек прямо советуют вместо него более дешёвые аналоги вроде FreeTaxUSA, которые «настолько же просты и намного дешевле».'
};

fs.writeFileSync(outPath, JSON.stringify(result, null, 2) + '\n', 'utf8');
console.log('written:', outPath);
console.log('opinions copied:', raw.length);
console.log('pros:', result.pros.length, 'cons:', result.cons.length, 'verdict length:', result.verdict.length);
