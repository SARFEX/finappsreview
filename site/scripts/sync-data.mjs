// Синхронизирует данные в src/data — единый источник для сборки:
//  1) database/apps.json -> src/data/apps.json
//  2) data-site/opinions/<slug>.json -> агрегат src/data/opinions.json (карта slug -> пакет мнений)
import { syncLogos } from "../../tools/logo-manifest.mjs";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, "..", "..");

// 1) приложения
const src = path.join(root, "database", "apps.json");
const dst = path.join(root, "site", "src", "data", "apps.json");
fs.mkdirSync(path.dirname(dst), { recursive: true });
fs.copyFileSync(src, dst);
console.log(`sync: ${src} -> ${dst}`);

// 2) мнения: агрегат { slug: { verdict, pros, cons, opinions } }
const opinionsDir = path.join(root, "data-site", "opinions");
const opinionsOut = path.join(root, "site", "src", "data", "opinions.json");
const agg = {};
if (fs.existsSync(opinionsDir)) {
  for (const f of fs.readdirSync(opinionsDir).filter((x) => x.endsWith(".json"))) {
    try {
      const pkg = JSON.parse(fs.readFileSync(path.join(opinionsDir, f), "utf8"));
      if (pkg.slug && Array.isArray(pkg.opinions)) agg[pkg.slug] = {
        verdict: pkg.verdict ?? "",
        pros: pkg.pros ?? [],
        cons: pkg.cons ?? [],
        opinions: pkg.opinions ?? [],
      };
    } catch (e) {
      console.error(`[sync] мнения: пропущен битый файл ${f}: ${e.message}`);
    }
  }
}
fs.writeFileSync(opinionsOut, JSON.stringify(agg, null, 0), "utf8");
console.log(`sync: opinions aggregate -> ${opinionsOut} (${Object.keys(agg).length} apps)`);

console.log("sync: app logos", syncLogos().length);
