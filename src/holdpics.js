// hold pictures (app 2.2; app 2.4: one per shape, J1.webp, E19.webp ...): one picture per hold shape, rendered from its print file (holdgen app_pics.py) in the family's
// two colours. Each file holds two views side by side: on the left the hold face-on, centred on its T-nut, which the card
// turns the way the hold is fixed on the board; on the right a three-quarter view from above the grip.
// The phone app reads them from holds/H###.webp. The web build has no folder next to it, so it carries them inline
// (ZK_PICS, base64) and makes a blob URL the first time a picture is shown.
const PIC_URL = {};
function holdPic(id) {   // id: the shape's code (before v10: the hold's id)
  if (PIC_URL[id]) return PIC_URL[id];
  if (typeof ZK_PICS === 'undefined') return (PIC_URL[id] = 'holds/' + id + '.webp');
  const s = ZK_PICS[id];
  if (!s) return '';
  const b = atob(s), u = new Uint8Array(b.length);
  for (let i = 0; i < b.length; i++) u[i] = b.charCodeAt(i);
  return (PIC_URL[id] = URL.createObjectURL(new Blob([u], { type: 'image/webp' })));
}
// view: 'face' or 'three'; turn: degrees clockwise (the hold's rotation on the board), face view only
const holdPicHTML = (h, view, turn) => {
  const u = holdPic(h.shape || h.id);
  return u ? `<span class="hpic ${view}"${turn ? ` style="transform:rotate(${turn}deg)"` : ''}><img src="${u}" alt="" loading="lazy" decoding="async" draggable="false"></span>` : '';
};
