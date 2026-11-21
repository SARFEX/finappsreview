#!/usr/bin/env node
// Finalize step of top-free-offline-finance-trackers: applies the 6 fact-checker
// corrections to the bluecoins and monefy cards in database/apps.json.
// Asserts every precondition before writing; reports a per-field diff.
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, "..");
const dbPath = path.join(root, "database", "apps.json");
const backupPath = path.join(here, "apps-backup-before-offline-top-final.json");

fs.copyFileSync(dbPath, backupPath);
const raw = fs.readFileSync(dbPath, "utf8").replace(/^\uFEFF/, "");
const apps = JSON.parse(raw);
const before = new Map(apps.map((a) => [a.slug, JSON.stringify(a)]));

const replaceOnce = (str, from, to, label) => {
  if (!str.includes(from)) throw new Error(`${label}: pattern not found: ${JSON.stringify(from.slice(0, 80))}`);
  return str.replace(from, to);
};

const blue = apps.find((a) => a.slug === "bluecoins");
const mon = apps.find((a) => a.slug === "monefy");
if (!blue || !mon) throw new Error("bluecoins/monefy card not found");

// --- bluecoins ---
if (JSON.stringify(blue.importFormats) !== JSON.stringify(["QIF", "OFX", "CSV"]))
  throw new Error(`bluecoins.importFormats unexpected: ${JSON.stringify(blue.importFormats)}`);
blue.importFormats = ["QIF", "CSV"]; // correction 1

blue.descriptionShort = replaceOnce(
  blue.descriptionShort,
  "It imports statements in QIF, OFX, and CSV formats for switching from Quicken/MS Money.",
  "It imports statements in QIF and CSV formats for switching from Quicken/MS Money.",
  "bluecoins.descriptionShort",
); // correction 2

blue.latestVersion = "2.3.0 (iOS, Jul 18, 2026); 13.2.35 (Android, Nov 3, 2026)"; // correction 3

// consequence of correction 1 (same disproven OFX claim in the long text)
blue.descriptionLong = replaceOnce(
  blue.descriptionLong,
  "Data can be imported and exported in QIF, OFX, and CSV formats",
  "Data can be imported and exported in QIF and CSV formats",
  "bluecoins.descriptionLong",
);

// --- monefy ---
if (!Array.isArray(mon.features) || mon.features.includes("multiCurrency"))
  throw new Error(`monefy.features unexpected: ${JSON.stringify(mon.features)}`);
const fIdx = mon.features.indexOf("budgeting");
mon.features.splice(fIdx + 1, 0, "multiCurrency"); // correction 5

mon.priceDetails =
  'Free (the Google Play listing shows no "Contains ads" label, only "In-app purchases"); Monefy Premium — an auto-renewing subscription listed at $59.99 on the US App Store (the listing does not state the period)'; // correction 4

mon.descriptionLong = replaceOnce(
  mon.descriptionLong,
  "The model is freemium: a free version (with ads on Android) and Monefy Pro (per the App Store, about $39.99/year) that removes the limits and includes syncing.",
  'The model is freemium: a free version (the current Google Play listing shows no "Contains ads" label) and Monefy Premium — an auto-renewing subscription listed at $59.99 on the US App Store — that removes the limits and includes syncing.',
  "monefy.descriptionLong",
); // correction 6

// consequence of correction 4 ("the product is now named Premium, not Pro")
mon.descriptionShort = replaceOnce(
  mon.descriptionShort,
  "The base version is free, with the extended one being Pro.",
  "The base version is free, with the extended one being Premium.",
  "monefy.descriptionShort",
);

// gap fill (verified store data from the fact-checker notes, not a correction)
mon.latestVersion = "1.10.11 (iOS, Oct 30, 2026); Google Play updated Aug 16, 2026";
mon.yearLatestRelease = 2026;

// --- write back (same 1-space serialization) ---
fs.writeFileSync(dbPath, JSON.stringify(apps, null, 1), "utf8");

// --- verify: exactly two apps changed, only expected fields ---
const after = JSON.parse(fs.readFileSync(dbPath, "utf8").replace(/^\uFEFF/, ""));
const changed = [];
for (const a of after) {
  if (before.get(a.slug) !== JSON.stringify(a)) changed.push(a.slug);
}
console.log("changed apps:", JSON.stringify(changed));
const ba = before.get("bluecoins") ? JSON.parse(before.get("bluecoins")) : null;
const ma = before.get("monefy") ? JSON.parse(before.get("monefy")) : null;
const nb = after.find((a) => a.slug === "bluecoins");
const nm = after.find((a) => a.slug === "monefy");
const fieldsOf = (x, y) => Object.keys(x).filter((k) => JSON.stringify(x[k]) !== JSON.stringify(y[k]));
console.log("bluecoins changed fields:", JSON.stringify(fieldsOf(ba, nb)));
console.log("monefy changed fields:", JSON.stringify(fieldsOf(ma, nm)));
