// Paste into the Overleaf page (Chrome JS tool) with the target file open in the editor.
// Fill C (from make_changes.py "changes"), OLD and NEW (its "old"/"new" SHA-256). Returns booleans only.
const C = [/* [from, to, insert], ... */];
const OLD = '', NEW = '';
const sha = async s => [...new Uint8Array(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(s)))]
  .map(b => b.toString(16).padStart(2, '0')).join('');
const v = document.querySelector('.cm-content').cmView.view;
const ok0 = (await sha(v.state.doc.toString())) === OLD;
let i = C.length, bad = false;
if (ok0) {
  while (i > 0) {                                   // back to front, so earlier offsets stay valid
    const b = C.slice(Math.max(0, i - 25), i);
    v.dispatch({changes: b.map(([from, to, insert]) => ({from, to, insert}))});
    i -= b.length;
    await new Promise(r => setTimeout(r, 900));     // let the OT channel acknowledge
    if (/Disconnected|Out of sync|offline/i.test(document.body.innerText.slice(0, 4000))) { bad = true; break; }
  }
}
({ok0, left: i, bad, okNew: (await sha(v.state.doc.toString())) === NEW});
