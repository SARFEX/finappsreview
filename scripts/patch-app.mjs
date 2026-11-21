import fs from "node:fs";
const F = "site/src/pages/app/[slug].astro";
let t = fs.readFileSync(F, "utf8");
if (!t.includes("node:fs")) {
  t = t.replace("import BaseLayout from", 'import { existsSync } from "node:fs";\nimport path from "node:path";\nimport BaseLayout from');
}
const anchor = "const { app } = Astro.props;";
if (!t.includes("const hasLogo")) {
  t = t.replace(anchor, anchor + '\nconst logoPath = "/logos/" + app.slug + ".png";\nconst hasLogo = existsSync(path.resolve("public", "logos", app.slug + ".png"));\nconst appStoreUrl = typeof app.appStoreUrl === "string" ? app.appStoreUrl : null;\nconst googlePlayUrl = typeof app.googlePlayUrl === "string" ? app.googlePlayUrl : null;');
}
if (!t.includes("app-head-left")) {
  t = t.replace(
    `    <div class="app-header">
      <h1>{app.name}</h1>`,
    `    <div class="app-header">
      <div class="app-head-left">
        {hasLogo && <img class="app-logo" src={logoPath} alt={app.name + " logo"} width="44" height="44" loading="lazy" />}
        <h1>{app.name}</h1>
      </div>`
  );
}
if (!t.includes("store-badges")) {
  t = t.replace(
    `    <h2>Quick overview</h2>`,
    `    {(appStoreUrl || googlePlayUrl) && (
      <div class="store-badges">
        {appStoreUrl && (
          <a href={appStoreUrl} rel="nofollow noopener" target="_blank">
            <svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M17.05 20.28c-.98.95-2.05.86-3.08.35-1.09-.5-2.09-.48-3.24 0-1.44.62-2.2.44-3.06-.35C2.79 15.25 3.51 7.59 9.05 7.31c1.35.07 2.29.74 3.08.8.99-.2 1.95-.86 3.11-.81 1.43.11 2.5.65 3.19 1.68-2.9 1.76-2.44 5.61.44 6.72-.6 1.61-1.37 3.2-2.82 4.58zM12.03 7.25c-.15-2.23 1.66-4.07 3.74-4.25.29 2.58-2.34 4.5-3.74 4.25z"/></svg>
            App Store
          </a>
        )}
        {googlePlayUrl && (
          <a href={googlePlayUrl} rel="nofollow noopener" target="_blank">
            <svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M3.6 1.8 13.7 12 3.6 22.2c-.4-.2-.6-.6-.6-1.1V2.9c0-.5.2-.9.6-1.1zm11.5 8.7L5.3 1.1l10.9 10.7-1.1 1.2zM18.8 8.9l2.9 1.7c.9.5.9 1.8 0 2.3l-2.9 1.7-2.3-2.3 2.3-2.4zM5.3 22.9l9.8-9.4 1.1 1.2L5.3 22.9z"/></svg>
            Google Play
          </a>
        )}
      </div>
    )}
    <h2>Quick overview</h2>`
  );
}
fs.writeFileSync(F, t, "utf8");
console.log("app page patched");
