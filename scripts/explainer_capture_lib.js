// Helpers put in front of every explainer capture step (scripts/explainer_capture.py).
// A step file is an async expression that returns what to report, e.g.:
//   (async () => { const x = window.__x; x.btn('+ Add').click(); await x.sleep(1500);
//                  return {add: x.rect(x.btn('Create'))}; })()
window.__x = {
  // wait ms milliseconds
  sleep: ms => new Promise(r => setTimeout(r, ms)),
  // type into a React text box (plain .value = v is ignored by React)
  setVal(el, v) {
    const p = el.tagName === 'TEXTAREA' ? HTMLTextAreaElement.prototype : HTMLInputElement.prototype;
    Object.getOwnPropertyDescriptor(p, 'value').set.call(el, v);
    el.dispatchEvent(new Event('input', {bubbles: true}));
  },
  // element box in screenshot pixels [x1, y1, x2, y2] (CSS px x 2), for storyboard timed_boxes / tap
  rect(el) {
    if (!el) return null;
    const r = el.getBoundingClientRect();
    return [r.left, r.top, r.right, r.bottom].map(v => Math.round(v * 2));
  },
  // visible button whose text is t (any case)
  btn(t) {
    return [...document.querySelectorAll('button')]
      .find(b => b.innerText.trim().toUpperCase() === t.toUpperCase() && b.offsetParent);
  },
  // open an MUI dropdown (it opens on mousedown) and pick the option with text t
  async pick(combo, t) {
    combo.dispatchEvent(new MouseEvent('mousedown', {bubbles: true}));
    await window.__x.sleep(400);
    [...document.querySelectorAll('li[role=option]')].find(o => o.innerText.trim() === t)?.click();
    await window.__x.sleep(300);
  },
};
