#!/usr/bin/env node
// Verifies that the EN and CS dictionaries have the same keys and that every
// key used by the UI or emitted by the Rust automation layer exists in both.
import fs from "node:fs";
import path from "node:path";

const root = path.resolve(import.meta.dirname, "..");
const i18n = fs.readFileSync(path.join(root, "src/i18n.ts"), "utf8");

function dictionary(name) {
  const match = i18n.match(new RegExp(`const ${name}: Dict = \\{([\\s\\S]*?)\\n\\};`));
  if (!match) throw new Error(`Dictionary ${name} not found`);
  return new Set([...match[1].matchAll(/^\s*"([^"]+)":/gm)].map((m) => m[1]));
}

const en = dictionary("EN");
const cs = dictionary("CS");

function walk(dir) {
  const out = [];
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    const full = path.join(dir, entry.name);
    if (entry.isDirectory()) out.push(...walk(full));
    else if (/\.(ts|tsx)$/.test(entry.name)) out.push(full);
  }
  return out;
}

const used = new Set();
for (const file of walk(path.join(root, "src"))) {
  const text = fs.readFileSync(file, "utf8");
  for (const m of text.matchAll(/\btr\("([^"]+)"/g)) used.add(m[1]);
  for (const m of text.matchAll(/\bt\(lang,\s*"([^"]+)"/g)) used.add(m[1]);
}

function walkRust(dir) {
  const out = [];
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    const full = path.join(dir, entry.name);
    if (entry.isDirectory()) out.push(...walkRust(full));
    else if (entry.name.endsWith(".rs")) out.push(full);
  }
  return out;
}

for (const file of walkRust(path.join(root, "src-tauri/src"))) {
  const text = fs.readFileSync(file, "utf8");
  for (const m of text.matchAll(/"(status\.[a-zA-Z0-9_.]+)"/g)) used.add(m[1]);
  for (const m of text.matchAll(/"(calibration\.[a-zA-Z0-9_.]+)"/g)) used.add(m[1]);
}

const errors = [];
for (const key of used) {
  if (!en.has(key)) errors.push(`used key missing in EN: ${key}`);
  if (!cs.has(key)) errors.push(`used key missing in CS: ${key}`);
}
for (const key of en) if (!cs.has(key)) errors.push(`EN-only key: ${key}`);
for (const key of cs) if (!en.has(key)) errors.push(`CS-only key: ${key}`);

console.log(
  `i18n: EN=${en.size}, CS=${cs.size}, used=${used.size}${errors.length ? "" : " — OK"}`,
);
if (errors.length) {
  for (const error of errors) console.error(error);
  process.exit(1);
}
