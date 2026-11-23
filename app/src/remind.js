// ================= training-day reminders (app 2.0) =================
// A phone notification at the chosen time (S.set.remindAt, default 17:00) on training days: the 4-week plan's days with
// the session's name, or, without a plan, the weekdays picked in Settings (S.set.remindDays). Two weeks are scheduled
// ahead and rescheduled shortly after any change (remindSoon from every save), so a missed or moved plan session moves its
// reminder too, and a day you already trained gets none. Phone app only (ZK_NATIVE.notify).
const REMIND = { timer: 0, last: '' };
const canRemind = () => NATIVE && !!(window.ZK_NATIVE && window.ZK_NATIVE.notify);
const remindDays = () => Array.isArray(S.set.remindDays) && S.set.remindDays.length ? S.set.remindDays : DEFAULT_DAYS[3];
function remindList() {
  const [hh, mm] = String(S.set.remindAt || '17:00').split(':').map(Number), now = Date.now(), angle = S.set.angle, pl = planOf();
  const when = d => { const x = dOf(d); x.setHours(isFinite(hh) ? hh : 17, isFinite(mm) ? mm : 0, 0, 0); return x.getTime(); };
  const trainedToday = S.sessions.some(s => s.cid === me().id && ymd(new Date(s.startedAt)) === today());
  const out = [];
  if (pl && pl.sessions.some(x => !x.done)) {
    for (const s of planSchedule(pl)) { const ms = when(s.date); if (ms > now) out.push({ at: ms, title: t('Training today'), body: t('{type} at {a}°. Warm up first, then have a good session.', { type: sessName(s.x.type, s.x.style), a: angle }) }); }
  } else {
    const days = new Set(remindDays());
    for (let k = 0; k < 14; k++) {
      const d = addDays(today(), k), ms = when(d);
      if (!days.has(dOf(d).getDay()) || ms <= now || (k === 0 && trainedToday)) continue;
      out.push({ at: ms, title: t('Training today'), body: t('Open Zekreet to see what to climb today.') });
    }
  }
  return out.filter(n => n.at - now < 15 * 864e5).slice(0, 20).map((n, i) => Object.assign({ id: 7000 + i }, n));
}
function remindSoon(wait = 1500) { if (!canRemind()) return; clearTimeout(REMIND.timer); REMIND.timer = setTimeout(remindNow, wait); }
async function remindNow() {
  if (!canRemind()) return;
  const list = S.set.remind ? remindList() : [], key = JSON.stringify(list) + LANG;
  if (key === REMIND.last) return;
  try { await window.ZK_NATIVE.notify.set(list, t('Training reminders')); REMIND.last = key; } catch (e) { logError('Reminders: ' + ((e && e.message) || e)); }
}
function remindSettings() {
  if (!canRemind()) return '';
  const on = !!S.set.remind, pl = planOf() && planOf().sessions.some(x => !x.done);
  return `<h3 class="h2">${t('Reminders')}</h3>
  <label class="toggle"><span><b>${t('Remind me on training days')}</b><p>${pl ? t('A notification on the days your 4-week plan has a session, naming the session.') : t('A notification on the days you pick.')}</p></span><span class="switch"><input type="checkbox" id="remindOn" ${on ? 'checked' : ''}><i></i></span></label>
  ${on ? `<label class="field"><span>${t('Time')}</span><input type="time" id="remindAt" value="${esc(S.set.remindAt || '17:00')}" dir="ltr"></label>
  ${pl ? `<p class="small muted">${t('Days: {days}, from your plan.', { days: planDays(planOf()).map(weekdayName).join(SEP()) })}</p>` : `<div class="field"><span>${t('Training days')}</span><div class="chips daychips">${[1, 2, 3, 4, 5, 6, 0].map(wd => `<button class="chip" data-act="remindDay" data-v="${wd}" aria-pressed="${remindDays().includes(wd)}">${weekdayName(wd)}</button>`).join('')}</div></div>`}` : ''}`;
}
async function remindToggle(on) {
  if (on && !(await window.ZK_NATIVE.notify.allowed(true).catch(() => false))) {
    S.set.remind = false; saveSettings(); render();
    toast(t('Notifications are off for Zekreet. Turn them on in the phone’s settings to get reminders.')); return false;
  }
  S.set.remind = on; saveSettings(); remindSoon(100); render();
  if (on) toast(t('Reminders on'));
  return true;
}
function initRemind() {
  if (!canRemind()) return;
  document.addEventListener('change', e => {
    const el = e.target;
    if (el.id === 'remindOn') remindToggle(el.checked);
    if (el.id === 'remindAt' && /^\d\d:\d\d$/.test(el.value)) { S.set.remindAt = el.value; saveSettings(); remindSoon(100); }
  });
  window.ZK_NATIVE.notify.onTap(() => { if (V.wall || V.hang) return; V.tab = 'train'; closeSheet(); render(true); }); // tapping a reminder opens Train
  remindSoon(2500);
}
const REMIND_ACTIONS = {
  remindDay(el) {
    const wd = +el.dataset.v, cur = remindDays(), days = cur.includes(wd) ? cur.filter(x => x !== wd) : cur.concat(wd);
    if (!days.length) { toast(t('Keep at least one training day')); return; }
    S.set.remindDays = days.sort((a, b) => a - b); saveSettings(); render();
  },
};
