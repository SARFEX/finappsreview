# DESIGN.md — FinAppsReview (finapps.review) · «Soft Systems» (направление 04 + lime)

Мир: тихая система на почти-белом, 1px границы, мягкая тень на карточках,
один кислотно-оливковый акцент lime. Строгий минимализм 2026–2027.
Тёмная тема — та же система с приглушённым акцентом.

## Токены
- Светлая: bg #f7f7f8 · surface #ffffff · surface-2 #fafafa · border #e4e4e7
  · text #18181b · muted #52525b
- Тёмная: bg #0f0f12 · surface #17171b · surface-2 #1c1c22 · border #2a2a32
  · text #f4f4f5 · muted #a1a1aa
- Акцент lime: light #4d7c0f · dark #b9ed76 (контраст ≥4.5:1 на своих темах)
- Радиусы: карточки 12px · чипы/теги 8px · кнопки-переключатели 8px
- Сетка: maxw 1080px · паддинг зоны 32px · gap карточек 14px
- Тень карточки: 0 6px 16px -6px rgba(0,0,0,.12), 0 1px 3px rgba(0,0,0,.06);
  hover: подъём -2px + тень 0 12px 28px -8px

## Типографика
Inter (400/500/600/700/800). H1 30-46px -0.03em · lead 17px · body 15px/1.6 ·
мета/теги 10.5–13px, tabular-nums для чисел. Акцент словом — через <em>
(цвет акцента, без курсива). Никаких gradient-текстов и eyebrow-надписей.

## Компоненты
- Шапка: surface + 1px border, sticky; логотип Fin**Catalog** (Catalog — акцент);
  переключатель темы (иконка SVG солнце/луна).
- Карточки: surface + 1px border + мягкая тень; hover: translateY(-2px).
- Чипы/теги: surface-2 + border, 8px, паддинг 8×14 (теги 4×9); акцентный тег —
  lime 8% фон.
- Топ-лист: строки с 1px разделителем, номер акцентом, tabular-nums.
- Hero: слева, H1 с em-акцентом, строка «2,212 apps · …» tabular-nums.
- Разделители — 1px border; двойные/декоративные линейки запрещены.

## Голос
Спокойный, фактический, приватностный. Без превосходных степеней без фактов.
Имя каталога — FinAppsReview. Имя продукта владельца — строчное «onbalance»,
терминология бренда: cash-flow planner, organizations, end-to-end encrypted sync.

## Тёмная тема
[data-theme="dark"], выбор в localStorage, инициализация до отрисовки
(без вспышки), переключатель в шапке. color-scheme синхронно.
