// ================= climbers, lists and projects, hold search =================

// ---- climbers ----
function sheetClimbers() {
  openSheet(`<h2>${t('Who’s climbing?')}</h2><p class="small muted">${t('Each climber keeps their own logbook, projects, sessions and height. Problems and lists are shared.')}</p>
  <ul class="climbers pickc">${S.climbers.map(c => `<li><button data-act="useClimber" data-id="${c.id}" aria-pressed="${c.id === me().id}"><span class="avatar${c.id === me().id ? ' on' : ''}">${esc(initials(cn(c)))}</span><span class="t"><b>${esc(cn(c))}</b><span class="muted small">${t('{h} cm', { h: c.height })}</span></span>${c.id === me().id ? ICON.check : ''}</button></li>`).join('')}</ul>
  <h3 class="h2">${t('Add a climber')}</h3>
  <div class="row"><label class="field" style="flex:2"><span>${t('Name')}</span><input type="text" id="ncName" maxlength="40" placeholder="${t('Name')}"></label><label class="field" style="flex:1"><span>${t('Height, cm')}</span><input type="number" id="ncH" min="100" max="215" value="170" inputmode="numeric"></label></div>
  <div class="foot"><button class="btn" data-act="closeSheet">${t('Close')}</button><button class="btn primary" data-act="saveClimber">${ICON.plus}${t('Add and switch')}</button></div>`);
}
function useClimber(id) {
  const c = S.climbers.find(x => x.id === id); if (!c) return;
  if (V.wall) flushTries();
  S.set.climber = c.id; S.set.height = c.height; S.set.name = c.name; saveSettings();
  closeSheet(); render(); toast(t('{name} is climbing', { name: iso(cn(c)) }));
}
function saveClimber() {
  const name = ($('#ncName').value || '').trim().slice(0, 40); if (!name) { toast(t('Give the climber a name')); return; }
  const h = Math.max(100, Math.min(215, Math.round(+$('#ncH').value) || 170));
  const c = { id: uid(), name, height: h, createdAt: Date.now() };
  S.climbers.push(c); saveExtras(); useClimber(c.id);
}
function removeClimber() {
  const c = me(); if (c.id === S.climbers[0].id) return;
  const n = myEntries(c.id).length, nm = { name: iso(cn(c)) };
  sheetConfirm(n ? tp('Remove {name} and their {n} logbook entry?|Remove {name} and their {n} logbook entries?', n, nm) : t('Remove {name}?', nm), t('Remove'), () => {
    for (const [pid, l] of S.logs) if (l.entries.some(e => !e.del && cidOf(e) === c.id)) putLog(pid, l.entries.map(e => cidOf(e) === c.id ? { ...e, del: true } : e));
    S.climbers = S.climbers.filter(x => x.id !== c.id); delete S.projects[c.id];
    S.sessions = S.sessions.filter(s => s.cid !== c.id); delete S.plans[c.id]; if (S.active && S.active.cid === c.id) S.active = null;
    saveExtras(); useClimber(S.climbers[0].id); toast(t('Removed {name}', nm));
  });
}

// ---- lists ----
function sheetNewList(pid) {
  openSheet(`<h2>${t('New list')}</h2><p class="small muted">${t('A list is a set of problems you climb in order, like a warm-up circuit or this month’s benchmarks. Everyone on this phone shares lists.')}</p>
  <label class="field"><span>${t('Name')}</span><input type="text" id="lsName" maxlength="40" placeholder="${t('Warm-up circuit')}"></label>
  <div class="foot"><button class="btn" data-act="closeSheet">${t('Cancel')}</button><button class="btn primary" data-act="saveList">${ICON.save}${pid ? t('Create and add') : t('Create')}</button></div>`, { pid });
}
function saveList() {
  const name = ($('#lsName').value || '').trim().slice(0, 40); if (!name) { toast(t('Give the list a name')); return; }
  const pid = SH.pid, l = { id: uid(), name, pids: pid ? [pid] : [], createdAt: Date.now() };
  S.lists.push(l); saveExtras(); closeSheet();
  if (!pid && V.tab === 'climb' && V.route === 'list') A.fList({ dataset: { v: l.id } }); else render();
  toast(pid ? t('Added to {name}', { name: iso(name) }) : t('Made {name}. Add problems from their More button.', { name: iso(name) }));
}
function toggleInList(listId, pid) {
  const l = S.lists.find(x => x.id === listId); if (!l) return false;
  const i = l.pids.indexOf(pid); if (i >= 0) l.pids.splice(i, 1); else l.pids.push(pid);
  saveExtras(); return i < 0;
}
function sheetProblemMore(p) {
  const edit = canEditProblem(p);
  openSheet(`<h2>${esc(pname(p))}</h2><p class="small muted">${t('V{g} at {a}°', { g: gradeOf(p), a: p.angle })}</p>
  <div class="menu">
    <button class="btn" data-act="${edit ? 'editProblem' : 'copyProblem'}">${edit ? ICON.edit + t('Edit in the setter') : ICON.copy + t('Copy into the setter')}</button>
    <button class="btn" data-act="share">${ICON.share}${t('Share')}</button>
    <button class="btn" data-act="findSimilar">${ICON.holds}${t('Problems with the same start')}</button>
  </div>
  <h3 class="h2">${t('Lists')}</h3>
  ${S.lists.length ? `<div class="chips">${S.lists.map(l => `<button class="chip" data-act="listToggle" data-id="${l.id}" aria-pressed="${l.pids.includes(p.id)}">${l.pids.includes(p.id) ? smallIcon(ICON.check) : ''}${esc(l.name)}</button>`).join('')}</div>` : `<p class="small muted">${t('No lists yet.')}</p>`}
  <button class="btn ghost" style="margin-top:8px" data-act="newListFor">${ICON.plus}${t('New list with this problem')}</button>`, { pid: p.id });
}
function renameList() {
  const l = S.lists.find(x => x.id === V.f.list); if (!l) return;
  openSheet(`<h2>${t('Rename list')}</h2><label class="field"><span>${t('Name')}</span><input type="text" id="lsName" maxlength="40" value="${esc(l.name)}"></label>
  <div class="foot"><button class="btn" data-act="closeSheet">${t('Cancel')}</button><button class="btn primary" data-act="doRenameList">${ICON.save}${t('Save')}</button></div>`, { id: l.id });
}

// ---- hold search: pick holds on the board ----
function viewPick() {
  const f = V.f, n = allProblems().filter(p => f.holds.length && usesHolds(p, f.holds, f.mirrorHolds)).length;
  const chips = f.holds.map(id => { const h = ZK.holeById.get(id); return `<button class="chip" aria-pressed="true" data-act="unpick" data-id="${id}">${h.label} · ${h.hold.id}${smallIcon(ICON.close)}</button>`; }).join('');
  return `<div class="panel-in">
  <div class="pv-nav"><button class="btn ghost" data-act="pickDone">${ICON.left}${t('Problems')}</button></div>
  <p class="eyebrow">${t('Hold search')}</p><h1 class="h1">${t('Find by holds')}</h1>
  <p class="small muted" style="margin-top:4px">${t('Tap holds on the board, up to six. You get every problem that uses all of them, at any angle.')}</p>
  <div class="chips" style="margin-top:12px">${chips || `<span class="small muted">${t('No holds picked yet.')}</span>`}</div>
  <label class="toggle"><span><b>${t('Count mirrored problems too')}</b><p>${t('Also matches problems that use the mirror image of these holds.')}</p></span><span class="switch"><input type="checkbox" id="pickMirror" ${f.mirrorHolds ? 'checked' : ''}><i></i></span></label>
  <div class="row" style="margin-top:14px"><button class="btn" data-act="fHoldClear" ${f.holds.length ? '' : 'disabled'}>${ICON.clear}${t('Clear')}</button><span class="spacer"></span><button class="btn primary" data-act="pickDone">${f.holds.length ? tp('Show {n} problem|Show {n} problems', n) : t('Done')}</button></div>
</div>`;
}
function pickTap(hole) {
  const a = V.f.holds, i = a.indexOf(hole.id);
  if (i >= 0) a.splice(i, 1); else if (a.length >= 6) { toast(t('Six holds at most')); return; } else a.push(hole.id);
  if (NATIVE) window.ZK_NATIVE.tap();
  render();
}
