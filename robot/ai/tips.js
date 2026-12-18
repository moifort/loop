// Info bubbles: <button class="tip" data-tip="…" aria-label="…">i</button>.
// Hover or focus shows the text, a click or tap pins it, Escape or a click elsewhere closes it.
(() => {
  const style = document.createElement('style');
  style.textContent = `
.tip{display:inline-grid !important;place-items:center !important;flex:none !important;width:17px !important;height:17px !important;min-height:0 !important;padding:0 !important;margin:0 0 0 5px !important;border:1px solid #9aa0a4 !important;border-radius:50% !important;background:white !important;color:#4d5357 !important;font:italic 600 11px/1 Georgia,serif !important;cursor:help !important;vertical-align:1px !important}
.tip:hover,.tip[aria-expanded=true]{background:#191a1c !important;border-color:#191a1c !important;color:white !important}
#tipBubble{position:fixed;z-index:1000;max-width:min(300px,calc(100vw - 16px));padding:9px 11px;border-radius:7px;background:#191a1c;color:#f3f4f4;font:13px/1.45 -apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;font-style:normal;text-align:left;box-shadow:0 6px 20px #0003;pointer-events:none}
#tipBubble[hidden]{display:none}
`;
  document.head.append(style);
  const bubble = document.createElement('div');
  bubble.id = 'tipBubble';
  bubble.setAttribute('role', 'tooltip');
  bubble.hidden = true;
  document.body.append(bubble);
  let pinned = null;

  function show(button) {
    bubble.textContent = button.dataset.tip;
    bubble.hidden = false;
    const box = button.getBoundingClientRect(), size = bubble.getBoundingClientRect();
    const left = Math.min(Math.max(8, box.left + box.width / 2 - size.width / 2), innerWidth - size.width - 8);
    const below = box.bottom + 8 + size.height < innerHeight || box.top < size.height + 8;
    bubble.style.left = left + 'px';
    bubble.style.top = (below ? box.bottom + 8 : box.top - size.height - 8) + 'px';
    button.setAttribute('aria-describedby', 'tipBubble');
  }
  function hide() {
    bubble.hidden = true;
    if (pinned) pinned.setAttribute('aria-expanded', 'false');
    pinned = null;
  }

  for (const button of document.querySelectorAll('.tip')) {
    button.type = 'button';
    button.setAttribute('aria-expanded', 'false');
    button.addEventListener('mouseenter', () => pinned || show(button));
    button.addEventListener('mouseleave', () => pinned || (bubble.hidden = true));
    button.addEventListener('focus', () => pinned || show(button));
    button.addEventListener('blur', () => pinned === button || pinned || (bubble.hidden = true));
    button.addEventListener('click', event => {
      event.stopPropagation();
      event.preventDefault();
      if (pinned === button) return hide();
      hide();
      pinned = button;
      button.setAttribute('aria-expanded', 'true');
      show(button);
    });
  }
  document.addEventListener('click', () => pinned && hide());
  document.addEventListener('keydown', event => event.key === 'Escape' && hide());
  addEventListener('scroll', () => pinned ? show(pinned) : (bubble.hidden = true), true);
  addEventListener('resize', hide);
})();
