// Коллекции контента (Content Layer API Astro 5).
// Статьи — markdown-файлы в src/content/articles; идентификатор записи (entry.id)
// — путь к файлу относительно base без расширения, он же slug страницы статьи.
import { defineCollection, z } from 'astro:content';
import { glob } from 'astro/loaders';

const articles = defineCollection({
  loader: glob({ pattern: '**/*.md', base: './src/content/articles' }),
  schema: z.object({
    title: z.string(),
    description: z.string(),
    date: z.string(),
    updated: z.string().date().optional(),
    keywords: z.array(z.string()),
  }),
});

export const collections = { articles };
