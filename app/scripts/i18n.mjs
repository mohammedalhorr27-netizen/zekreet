// Checks the translations. Run: npm run i18n
//   - collects every English text the code asks for: t('…'), tp('…'), N('…') and the list in src/lang/_extra.json
//   - for each language file in src/lang/, lists what's missing, and checks {placeholders} and plural forms
//   - writes src/lang/_keys.json (all English texts) for translators
// Add a language: make src/lang/<code>.json, add it to LANGS in src/i18n.js, then run this.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = path.join(path.dirname(fileURLToPath(import.meta.url)), '..');
const srcDir = path.join(root, 'src'), langDir = path.join(srcDir, 'lang');
const skip = new Set(['data.js', 'starters.js', 'i18n.js']);
const re = /\b(?:t|tp|N)\(\s*('(?:[^'\\\n]|\\.)*'|"(?:[^"\\\n]|\\.)*")/g;
const keys = new Set();
for (const f of fs.readdirSync(srcDir)) {
  if (!f.endsWith('.js') || skip.has(f)) continue;
  const text = fs.readFileSync(path.join(srcDir, f), 'utf8');
  for (const m of text.matchAll(re)) keys.add(new Function('return ' + m[1])());
}
const extraFile = path.join(langDir, '_extra.json');
if (fs.existsSync(extraFile)) for (const k of JSON.parse(fs.readFileSync(extraFile, 'utf8'))) keys.add(k);
const list = [...keys].sort();
fs.writeFileSync(path.join(langDir, '_keys.json'), JSON.stringify(list, null, 1) + '\n');
console.log(`${list.length} English texts in the app.`);

const holders = s => (s.match(/\{\w+\}/g) || []).sort().join(',');
const expectForms = { ar: 6, tr: 1 };
let problems = 0;
for (const f of fs.readdirSync(langDir)) {
  if (!/^[a-z]{2}\.json$/.test(f)) continue;
  const code = f.slice(0, 2), d = JSON.parse(fs.readFileSync(path.join(langDir, f), 'utf8'));
  const missing = list.filter(k => d[k] == null || d[k] === '');
  const unused = Object.keys(d).filter(k => !keys.has(k));
  const bad = [];
  for (const k of list) {
    const v = d[k]; if (v == null || v === '') continue;
    if (k.includes('|')) { const allowed = new Set(k.match(/\{\w+\}/g) || []); for (const h of v.match(/\{\w+\}/g) || []) if (!allowed.has(h)) bad.push(`unknown placeholder ${h}: ${JSON.stringify(k)} -> ${JSON.stringify(v)}`); }
    else if (holders(k) !== holders(v)) bad.push(`placeholders differ: ${JSON.stringify(k)} -> ${JSON.stringify(v)}`);
    if (k.includes('|')) {
      const want = expectForms[code] || 2, got = v.split('|').length;
      if (got !== want && !(code === 'tr' && got <= 2)) bad.push(`expected ${want} plural forms, got ${got}: ${JSON.stringify(k)} -> ${JSON.stringify(v)}`);
    }
  }
  console.log(`${code}: ${list.length - missing.length}/${list.length} translated, ${unused.length} unused, ${bad.length} problems`);
  if (process.argv.includes('-v')) { for (const k of missing) console.log('   missing:', JSON.stringify(k)); for (const k of unused) console.log('   unused:', JSON.stringify(k)); }
  for (const b of bad.slice(0, 20)) console.log('   ' + b);
  problems += bad.length;
}
if (problems) process.exitCode = 1;
