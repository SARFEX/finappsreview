import fs from "node:fs";
const F = "site/src/pages/app/[slug].astro";
let t = fs.readFileSync(F, "utf8");
if (t.includes("const PLAT_ICON")) { console.log("уже есть"); process.exit(0); }
const anchor = "const hasLogo = Boolean(logoManifest[app.slug]);";
const q = (s) => "'" + s.replaceAll("'", "\\'") + "'";
const icons = [
  ["reddit", '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><circle cx="12" cy="13" r="8"/><circle cx="16.5" cy="6.5" r="1.6"/><path d="M15.7 6.8 14.9 3l-3.4.8a.9.9 0 1 0 .2 1.7l2.6-.6.7 3" fill="none" stroke="currentColor" stroke-width="1.4"/><circle cx="9" cy="13" r="1.2" fill="#fff"/><circle cx="15" cy="13" r="1.2" fill="#fff"/><path d="M8.5 16c1.8 1.6 5.2 1.6 7 0" fill="none" stroke="#fff" stroke-width="1.3"/></svg>'],
  ["appstore", '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M17.05 20.28c-.98.95-2.05.86-3.08.35-1.09-.5-2.09-.48-3.24 0-1.44.62-2.2.44-3.06-.35C2.79 15.25 3.51 7.59 9.05 7.31c1.35.07 2.29.74 3.08.8.99-.2 1.95-.86 3.11-.81 1.43.11 2.5.65 3.19 1.68-2.9 1.76-2.44 5.61.44 6.72-.6 1.61-1.37 3.2-2.82 4.58zM12.03 7.25c-.15-2.23 1.66-4.07 3.74-4.25.29 2.58-2.34 4.5-3.74 4.25z"/></svg>'],
  ["googleplay", '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M3.6 1.8 13.7 12 3.6 22.2c-.4-.2-.6-.6-.6-1.1V2.9c0-.5.2-.9.6-1.1zm11.5 8.7L5.3 1.1l10.9 10.7-1.1 1.2zM18.8 8.9l2.9 1.7c.9.5.9 1.8 0 2.3l-2.9 1.7-2.3-2.3 2.3-2.4zM5.3 22.9l9.8-9.4 1.1 1.2L5.3 22.9z"/></svg>'],
  ["trustpilot", '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 2l2.9 6.3 6.9.8-5.1 4.7 1.4 6.8L12 17.2l-6.1 3.4 1.4-6.8L2.2 9.1l6.9-.8L12 2z"/></svg>'],
  ["g2", '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M15 9.5A3.5 3.5 0 1 0 15.5 14h-3"/></svg>'],
  ["capterra", '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M4 18 10 5l4 8 2-3 4 8H4z"/></svg>'],
  ["forum", '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M21 12a8 8 0 0 1-8 8H4l2-3a8 8 0 1 1 15-5z"/></svg>'],
  ["appsumo", '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M20 12H8m0 0 4-4m-4 4 4 4"/><rect x="3" y="5" width="17" height="14" rx="2"/></svg>'],
];
let platMap = "";
for (const [k, svg] of icons) platMap += `  ${k}: ${q(svg)},\n`;
const sent = [
  ["positive", '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M7 10v10M15 5.9 13.5 10H19a1.8 1.8 0 0 1 1.7 2.4l-2.3 6a1.8 1.8 0 0 1-1.7 1.1H7V10l4.4-6.6a1.6 1.6 0 0 1 2.9 1.4L15 5.9z"/></svg>'],
  ["negative", '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M17 14V4M9 19.9l1.5-4.9H5a1.8 1.8 0 0 1-1.7-2.4l2.3-6A1.8 1.8 0 0 1 7.3 5.4H17V14l-4.4 6.6a1.6 1.6 0 0 1-2.9-1.4l.6-1.7z"/></svg>'],
  ["mixed", '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M4 14h6l2-8 2 12 2-4h4"/></svg>'],
  ["neutral", '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M8 12h8"/></svg>'],
];
let sentMap = "";
for (const [k, svg] of sent) sentMap += `  ${k}: ${q(svg)},\n`;
const insert = `\nconst PLAT_ICON: Record<string, string> = {\n${platMap}};\nconst platIcon = (p: string) => PLAT_ICON[p] ?? PLAT_ICON.forum;\nconst SENT_ICON: Record<string, string> = {\n${sentMap}};\nconst sentIcon = (s: string) => SENT_ICON[s] ?? SENT_ICON.neutral;`;
if (!t.includes(anchor)) { console.error("anchor2 not found"); process.exit(1); }
t = t.replace(anchor, anchor + insert);
fs.writeFileSync(F, t, "utf8");
console.log("icon consts inserted");
