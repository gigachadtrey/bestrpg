(() => {
  'use strict';

  const SELECTOR = [
    '#websim-logo-container',
    'a[id*="websim-logo"]',
    '[id="websim-close-button"]',
    '[id="websim-logo"]',
    'a.show[href*="websim.com"]'
  ].join(',');

  const HIDE_CSS = `
    ${SELECTOR} {
      display: none !important;
      visibility: hidden !important;
      opacity: 0 !important;
      pointer-events: none !important;
    }
  `;

  function installStyle(root) {
    if (!root) return;
    const target = root.nodeType === 9 ? (root.head || root.documentElement) : (root.host ? root : null);
    if (!target || target.querySelector('#urlsim-watermark-killer-style')) return;
    
    const style = document.createElement('style');
    style.id = 'urlsim-watermark-killer-style';
    style.textContent = HIDE_CSS;
    target.appendChild(style);
  }

  function removeWatermark(root = document) {
    try {
      installStyle(root);
      const elements = root.querySelectorAll(SELECTOR);
      for (let i = 0; i < elements.length; i++) {
        elements[i].remove();
      }
    } catch (error) {}
  }

  const observedRoots = new WeakSet();
  function observeRoot(root) {
    if (!root || observedRoots.has(root)) return;
    observedRoots.add(root);
    removeWatermark(root);

    let timeout = null;
    const observer = new MutationObserver((mutations) => {
      // Prevent running immediately if we are already processing
      if (timeout) return;
      timeout = setTimeout(() => {
        timeout = null;
        removeWatermark(root);
      }, 100);
    });

    observer.observe(root, { childList: true, subtree: true });
  }

  // Hook into shadow DOM safely
  const attachShadow = Element.prototype.attachShadow;
  if (attachShadow) {
    Element.prototype.attachShadow = function (init) {
      const shadowRoot = attachShadow.call(this, init);
      if (shadowRoot) observeRoot(shadowRoot);
      return shadowRoot;
    };
  }

  // Initial cleanup
  installStyle(document);
  removeWatermark();
  observeRoot(document);

  // Traverse existing shadow roots without locking the thread
  const allElements = document.querySelectorAll('*');
  for (let i = 0; i < allElements.length; i++) {
    if (allElements[i].shadowRoot) {
      observeRoot(allElements[i].shadowRoot);
    }
  }
})();
