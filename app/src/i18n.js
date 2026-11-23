// ================= languages =================
// Every piece of text the app shows is written in English in the code and looked up here.
//   t('English text')                      the text in the current language (English if a translation is missing)
//   t('Hello {name}', { name })            {name} is filled in; escape user text with esc() when it goes into HTML
//   tp('{n} try|{n} tries', n)             plurals: forms separated by |, in the order of the language's plural
//                                          categories (see LANGS below). {n} is filled in automatically.
//   N('English text')                      marks text in a table that is translated later, when it is shown
//   tnum('{0} mm edge · {1} scallops')     text with numbers: digits are swapped for {0}, {1}… before the lookup
// Translations live in src/lang/<code>.json, keyed by the English text. build.mjs puts them into I18N.
// `npm run i18n` lists anything missing. Digits are always 0–9, in every language.
const LANGS = [
  { c: 'en', name: 'English', loc: 'en-GB', dir: 'ltr', script: 'latin', plural: ['one', 'other'] },
  { c: 'ar', name: 'العربية', loc: 'ar-QA', dir: 'rtl', script: 'arabic', plural: ['zero', 'one', 'two', 'few', 'many', 'other'] },
  { c: 'fr', name: 'Français', loc: 'fr', dir: 'ltr', script: 'latin', plural: ['one', 'other'] },
  { c: 'es', name: 'Español', loc: 'es', dir: 'ltr', script: 'latin', plural: ['one', 'other'] },
  { c: 'ur', name: 'اردو', loc: 'ur', dir: 'rtl', script: 'arabic', plural: ['one', 'other'] },
  { c: 'hi', name: 'हिन्दी', loc: 'hi', dir: 'ltr', script: 'deva', plural: ['one', 'other'] },
  { c: 'tr', name: 'Türkçe', loc: 'tr', dir: 'ltr', script: 'latin', plural: ['other'] },
  { c: 'nb', name: 'Norsk', loc: 'nb', dir: 'ltr', script: 'latin', plural: ['one', 'other'] },
  { c: 'de', name: 'Deutsch', loc: 'de', dir: 'ltr', script: 'latin', plural: ['one', 'other'] },
  { c: 'it', name: 'Italiano', loc: 'it', dir: 'ltr', script: 'latin', plural: ['one', 'other'] },
  { c: 'pt', name: 'Português', loc: 'pt-BR', dir: 'ltr', script: 'latin', plural: ['one', 'other'] },
];
let LANG = 'en', LN = LANGS[0];
const N = s => s;                         // marker: this English text is translated where it is shown
const MISSING = new Set();                // English texts that had no translation in the current language (for testing)
const fill = (s, v) => v ? s.replace(/\{(\w+)\}/g, (m, k) => k in v ? v[k] : m) : s;
function tr(k) { const d = typeof I18N !== 'undefined' ? I18N[LANG] : null; const s = d && d[k]; if (s == null || s === '') { if (LANG !== 'en') MISSING.add(k); return k; } return s; }
// right to left: "20°" after Arabic letters would show as "°20" (the number takes the sentence's direction), so angles
// are kept in a left-to-right isolate. deg() does the same for angles the code puts into a sentence itself.
const isoDeg = s => LN.dir === 'rtl' ? s.replace(/(^|[^\u2066\d.,])(\d+(?:[.,]\d+)?°)/g, '$1\u2066$2\u2069') : s;
const deg = a => LN.dir === 'rtl' ? '\u2066' + a + '°\u2069' : a + '°';
const t = (k, v) => isoDeg(fill(tr(k), v));
const prCache = {};
function tp(k, n, v) {
  const s = tr(k), forms = s.split('|'), translated = s !== k;   // untranslated text uses the English one/other forms
  let cat = n === 1 ? 'one' : 'other';
  if (translated) try { const p = prCache[LANG] || (prCache[LANG] = new Intl.PluralRules(LN.loc)); cat = p.select(n); } catch (e) { /* old WebView: one/other */ }
  const order = translated ? LN.plural : ['one', 'other'];
  let i = order.indexOf(cat); if (i < 0) i = order.length - 1;
  return isoDeg(fill(forms[Math.min(i, forms.length - 1)], Object.assign({ n }, v)));
}
// text with numbers in it, such as the hold notes from data.js: '47 mm incut lip' -> look up '{0} mm incut lip'
function tnum(s) {
  const nums = [], key = String(s).replace(/\d+(?:\.\d+)?/g, m => '{' + (nums.push(m) - 1) + '}');
  return t(key, Object.assign({}, nums));
}
const isRTL = () => LN.dir === 'rtl';
// how a list of parts is joined, and the full stop between sentences
const SEP = () => t(', ');
const joinList = a => a.filter(Boolean).join(SEP());
const DOT = () => t('. '), END = () => t('.');   // between sentences, and at the end of one (। in Hindi, ۔ in Urdu)

// language choice: 'auto' follows the device, otherwise a code from LANGS
function detectLang() {
  const list = navigator.languages && navigator.languages.length ? navigator.languages : [navigator.language || 'en'];
  for (const l of list) { let p = String(l).toLowerCase().split('-')[0]; if (p === 'no' || p === 'nn') p = 'nb'; if (LANGS.some(x => x.c === p)) return p; }
  return 'en';
}
function applyLang() {
  const pref = (typeof S !== 'undefined' && S.set && S.set.lang) || 'auto';
  LANG = pref !== 'auto' && LANGS.some(x => x.c === pref) ? pref : detectLang();
  LN = LANGS.find(x => x.c === LANG);
  const r = document.documentElement;
  r.lang = LN.c; r.dir = LN.dir; r.dataset.script = LN.script; r.dataset.lang = LN.c;
  for (const el of document.querySelectorAll('[data-i18n]')) el.textContent = t(el.dataset.i18n);
  for (const el of document.querySelectorAll('[data-i18n-aria]')) el.setAttribute('aria-label', t(el.dataset.i18nAria));
  for (const el of document.querySelectorAll('[data-i18n-title]')) el.title = t(el.dataset.i18nTitle);
  document.title = t('Zekreet board');
  monthCache = null;
}

// ---- numbers and dates: Western digits (0–9) in every language, Gregorian calendar ----
const numLoc = () => LN.loc + '-u-ca-gregory-nu-latn';
let monthCache = null;
function monthShort(i) { // i = 0..11
  if (!monthCache) { monthCache = []; try { const f = new Intl.DateTimeFormat(numLoc(), { month: 'short' }); for (let m = 0; m < 12; m++) monthCache.push(f.format(new Date(2026, m, 15)).replace('Sept', 'Sep')); } catch (e) { monthCache = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']; } }
  return monthCache[i];
}
function fmtNum(x, d = 1) { try { return new Intl.NumberFormat(numLoc(), { minimumFractionDigits: d, maximumFractionDigits: d }).format(x); } catch (e) { return x.toFixed(d); } }
// wraps text of unknown direction (a climber's name, a problem name) so it can't scramble the sentence around it
const bdi = s => '<bdi>' + esc(s) + '</bdi>';
const iso = s => '⁨' + s + '⁩';
