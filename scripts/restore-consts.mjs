import fs from "node:fs";
const F = "site/src/pages/app/[slug].astro";
let t = fs.readFileSync(F, "utf8");

if (t.includes("const sentIcon")) { console.log("sentIcon уже на месте"); }
else {
  const anchor = "  neutral: '<svg viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2\" stroke-linecap=\"round\" aria-hidden=\"true\"><circle cx=\"12\" cy=\"12\" r=\"9\"/><path d=\"M8 12h8\"/></svg>',\n};\n";
  if (!t.includes(anchor)) { console.error("anchor SENT_ICON closing not found"); process.exit(1); }
  const restore = anchor +
    `const sentIcon = (s: string) => SENT_ICON[s] ?? SENT_ICON.neutral;\n` +
    `const PLAT_NAME: Record<string, string> = {\n` +
    `  reddit: "Reddit", appstore: "App Store", googleplay: "Google Play", trustpilot: "Trustpilot",\n` +
    `  g2: "G2", capterra: "Capterra", forum: "Forum", appsumo: "AppSumo",\n` +
    `};\n` +
    `const platName = (p: string) => PLAT_NAME[p] ?? p;\n` +
    `const EXT_ICON = "<svg viewBox=\\"0 0 24 24\\" fill=\\"none\\" stroke=\\"currentColor\\" stroke-width=\\"1.8\\" stroke-linecap=\\"round\\" stroke-linejoin=\\"round\\" aria-hidden=\\"true\\"><path d=\\"M7 17 17 7M9 7h8v8\\"/></svg>";\n` +
    `const USER_ICON = "<svg viewBox=\\"0 0 24 24\\" fill=\\"none\\" stroke=\\"currentColor\\" stroke-width=\\"1.8\\" stroke-linecap=\\"round\\" aria-hidden=\\"true\\"><path d=\\"M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2\\"/><circle cx=\\"12\\" cy=\\"7\\" r=\\"4\\"/></svg>";\n` +
    `const CAL_ICON = "<svg viewBox=\\"0 0 24 24\\" fill=\\"none\\" stroke=\\"currentColor\\" stroke-width=\\"1.8\\" stroke-linecap=\\"round\\" aria-hidden=\\"true\\"><rect x=\\"3\\" y=\\"4\\" width=\\"18\\" height=\\"18\\" rx=\\"2\\"/><path d=\\"M16 2v4M8 2v4M3 10h18\\"/></svg>";\n` +
    `const MSG_ICON = "<svg viewBox=\\"0 0 24 24\\" fill=\\"none\\" stroke=\\"currentColor\\" stroke-width=\\"1.8\\" stroke-linecap=\\"round\\" stroke-linejoin=\\"round\\" aria-hidden=\\"true\\"><path d=\\"M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z\\"/></svg>";\n`;
  t = t.replace(anchor, restore);
  fs.writeFileSync(F, t, "utf8");
  console.log("consts восстановлены");
}
fs.writeFileSync(F, t, "utf8");
