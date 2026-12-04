// ================= WELCOME (first time on this site): bring Parker's progress over from the cut-paper game =================
// The cut-paper game lives at another address, and a game saved to the home screen keeps its own storage, so the way over
// is the save code: Settings → copy the save code there, paste it here. Shown once, when this site has no save yet.
function showWelcome() {
  const w = el('section', 'sheet welcome'); w.setAttribute('role', 'dialog');
  const paste = el('textarea', 'code'); paste.rows = 4; paste.placeholder = T('wel.paste');
  const status = el('p', 'note wel-status'), go = el('button', 'pill btn wide', T('wel.import')), fresh = el('button', 'pill btn wide wel-fresh', T('wel.fresh'));
  let ready = null;
  paste.oninput = () => { ready = null; go.textContent = T('wel.import'); status.textContent = ''; };
  go.onclick = () => {
    if (ready) { S = ready; writeSave(S); location.reload(); return; }
    let s; try { s = readSaveText(paste.value); } catch (e) { status.textContent = T(e.message === 'cut' ? 'ui.import.cut' : 'wel.bad'); return; }
    ready = s; go.textContent = T('wel.confirm');
    status.textContent = T('wel.summary').replace('{d}', s.dandelions).replace('{c}', Object.keys(s.album || {}).length)
      .replace('{o}', ((s.wardrobe && s.wardrobe.owned) || []).length).replace('{h}', s.house || 1).replace('{f}', Object.keys(s.friends || {}).length);
  };
  fresh.onclick = () => { w.remove(); };
  w.append(el('h2', 'wel-title', T('wel.title')), el('p', 'note', T('wel.text')), paste, status, go, fresh);
  document.getElementById('game').append(w);
}
