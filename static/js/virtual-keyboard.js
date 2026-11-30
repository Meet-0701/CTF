/**
 * Universal On-Screen Virtual Keyboard (Terminal Noir Theme)
 * Auto-attaches to text/password/email/tel/search inputs and [data-vkbd="true"].
 * Opens ONLY on explicit trigger button click (never on focus).
 */
(function () {
  'use strict';

  const KEYBOARD_SVG =
    '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' +
    '<rect x="2" y="5" width="20" height="14" rx="2"/>' +
    '<line x1="6" y1="9" x2="6.01" y2="9"/>' +
    '<line x1="10" y1="9" x2="10.01" y2="9"/>' +
    '<line x1="14" y1="9" x2="14.01" y2="9"/>' +
    '<line x1="18" y1="9" x2="18.01" y2="9"/>' +
    '<line x1="6" y1="13" x2="6.01" y2="13"/>' +
    '<line x1="10" y1="13" x2="10.01" y2="13"/>' +
    '<line x1="14" y1="13" x2="14.01" y2="13"/>' +
    '<line x1="18" y1="13" x2="18.01" y2="13"/>' +
    '<line x1="7" y1="16" x2="17" y2="16"/>' +
    '</svg>';

  const NUM_ROW = ['1', '2', '3', '4', '5', '6', '7', '8', '9', '0'];

  const ALPHA_ROWS = [
    ['q', 'w', 'e', 'r', 't', 'y', 'u', 'i', 'o', 'p'],
    ['a', 's', 'd', 'f', 'g', 'h', 'j', 'k', 'l'],
    ['SHIFT', 'z', 'x', 'c', 'v', 'b', 'n', 'm', 'BACKSPACE'],
    ['SYM', '{', '}', '_', 'SPACE', '-', '/', 'DONE']
  ];

  const SYM_ROWS = [
    ['!', '@', '#', '$', '%', '^', '&', '*', '(', ')'],
    ['[', ']', '{', '}', '<', '>', '=', '+', '_', '-'],
    ['ALPHA', '\\', '|', ':', ';', '"', "'", '?', 'BACKSPACE'],
    ['ALPHA', '.', ',', '~', 'SPACE', '`', '/', 'DONE']
  ];

  let activeInput = null;
  let activeTrigger = null;
  let isShift = false;
  let isSymbols = false;
  let panel = null;
  let rowsContainer = null;
  let targetLabel = null;
  let savedBodyPaddingBottom = '';

  function isEligibleInput(el) {
    if (!el || el.tagName !== 'INPUT') return false;
    if (el.dataset.vkbd === 'false') return false;
    if (el.disabled || el.readOnly) return false;
    if (el.closest('.vkbd-panel')) return false;
    const type = (el.getAttribute('type') || 'text').toLowerCase();
    if (el.dataset.vkbd === 'true') return true;
    return ['text', 'password', 'email', 'tel', 'search'].includes(type);
  }

  function createPanel() {
    if (panel) return panel;

    panel = document.createElement('div');
    panel.className = 'vkbd-panel';
    panel.setAttribute('role', 'dialog');
    panel.setAttribute('aria-label', 'On-screen virtual keyboard');
    panel.setAttribute('aria-hidden', 'true');

    const inner = document.createElement('div');
    inner.className = 'vkbd-inner';

    const topbar = document.createElement('div');
    topbar.className = 'vkbd-topbar';

    targetLabel = document.createElement('span');
    targetLabel.className = 'vkbd-target-label';
    targetLabel.textContent = '> VIRTUAL_INPUT';

    const closeBtn = document.createElement('button');
    closeBtn.type = 'button';
    closeBtn.className = 'vkbd-close-btn';
    closeBtn.setAttribute('aria-label', 'Close virtual keyboard');
    closeBtn.textContent = '[X] CLOSE';
    closeBtn.addEventListener('click', closeKeyboard);

    topbar.appendChild(targetLabel);
    topbar.appendChild(closeBtn);

    rowsContainer = document.createElement('div');
    rowsContainer.style.display = 'flex';
    rowsContainer.style.flexDirection = 'column';
    rowsContainer.style.gap = '6px';

    inner.appendChild(topbar);
    inner.appendChild(rowsContainer);
    panel.appendChild(inner);
    document.body.appendChild(panel);

    // Prevent stealing focus from input on mousedown
    panel.addEventListener('mousedown', function (e) {
      if (e.target.tagName !== 'BUTTON') return;
      e.preventDefault();
    });

    renderKeys();
    return panel;
  }

  function renderKeys() {
    if (!rowsContainer) return;
    rowsContainer.innerHTML = '';

    // Always render number row at top
    const numRowEl = document.createElement('div');
    numRowEl.className = 'vkbd-row';
    NUM_ROW.forEach(function (num) {
      numRowEl.appendChild(makeKeyBtn(num, num));
    });
    rowsContainer.appendChild(numRowEl);

    const layout = isSymbols ? SYM_ROWS : ALPHA_ROWS;
    layout.forEach(function (row) {
      const rowEl = document.createElement('div');
      rowEl.className = 'vkbd-row';
      row.forEach(function (token) {
        let label = token;
        let cls = 'vkbd-key';

        if (token === 'SHIFT') {
          label = isShift ? '⇧ ON' : '⇧';
          cls += ' vkbd-key-fn' + (isShift ? ' active' : '');
        } else if (token === 'BACKSPACE') {
          label = '⌫';
          cls += ' vkbd-key-fn';
        } else if (token === 'SYM') {
          label = '#+=';
          cls += ' vkbd-key-fn';
        } else if (token === 'ALPHA') {
          label = 'ABC';
          cls += ' vkbd-key-fn';
        } else if (token === 'SPACE') {
          label = 'SPACE';
          cls += ' vkbd-key-space';
        } else if (token === 'DONE') {
          label = '✓ DONE';
          cls += ' vkbd-key-done';
        } else {
          if (!isSymbols && isShift && /^[a-z]$/.test(token)) {
            label = token.toUpperCase();
          }
          if (token === '{' || token === '}' || token === '_') {
            cls += ' vkbd-key-flag';
          }
        }

        rowEl.appendChild(makeKeyBtn(token, label, cls));
      });
      rowsContainer.appendChild(rowEl);
    });
  }

  function makeKeyBtn(token, label, className) {
    const btn = document.createElement('button');
    btn.type = 'button';
    btn.className = className || 'vkbd-key';
    btn.textContent = label;
    btn.dataset.key = token;

    if (token === 'BACKSPACE') btn.setAttribute('aria-label', 'Backspace');
    else if (token === 'SHIFT') btn.setAttribute('aria-label', 'Toggle uppercase');
    else if (token === 'SPACE') btn.setAttribute('aria-label', 'Space');
    else if (token === 'DONE') btn.setAttribute('aria-label', 'Done typing');
    else if (token === 'SYM') btn.setAttribute('aria-label', 'Symbols layer');
    else if (token === 'ALPHA') btn.setAttribute('aria-label', 'Letters layer');

    btn.addEventListener('click', function (e) {
      e.stopPropagation();
      handleKeyPress(token);
    });
    return btn;
  }

  function handleKeyPress(token) {
    if (token === 'DONE') {
      closeKeyboard();
      return;
    }
    if (token === 'SHIFT') {
      isShift = !isShift;
      renderKeys();
      return;
    }
    if (token === 'SYM') {
      isSymbols = true;
      renderKeys();
      return;
    }
    if (token === 'ALPHA') {
      isSymbols = false;
      renderKeys();
      return;
    }

    if (!activeInput) return;

    const val = activeInput.value || '';
    let start = val.length;
    let end = val.length;

    try {
      if (typeof activeInput.selectionStart === 'number') {
        start = activeInput.selectionStart;
        end = activeInput.selectionEnd;
      }
    } catch (_) {
      // Some input types (e.g., email in older browsers) don't expose selectionStart
      start = val.length;
      end = val.length;
    }

    if (token === 'BACKSPACE') {
      if (start !== end) {
        activeInput.value = val.slice(0, start) + val.slice(end);
        setCursor(activeInput, start);
      } else if (start > 0) {
        activeInput.value = val.slice(0, start - 1) + val.slice(end);
        setCursor(activeInput, start - 1);
      }
    } else {
      let ch = token === 'SPACE' ? ' ' : token;
      if (!isSymbols && isShift && /^[a-z]$/.test(ch)) {
        ch = ch.toUpperCase();
      }
      activeInput.value = val.slice(0, start) + ch + val.slice(end);
      setCursor(activeInput, start + ch.length);
    }

    activeInput.dispatchEvent(new Event('input', { bubbles: true }));
    activeInput.dispatchEvent(new Event('change', { bubbles: true }));
  }

  function setCursor(input, pos) {
    try {
      input.focus({ preventScroll: true });
      if (typeof input.setSelectionRange === 'function') {
        input.setSelectionRange(pos, pos);
      }
    } catch (_) {
      // Ignore if input type doesn't support setSelectionRange
    }
  }

  function getFieldLabel(input) {
    if (input.id) {
      const lbl = document.querySelector('label[for="' + CSS.escape(input.id) + '"]');
      if (lbl && lbl.textContent.trim()) return '> ' + lbl.textContent.trim();
    }
    if (input.placeholder) return '> ' + input.placeholder;
    if (input.name) return '> ' + input.name.toUpperCase();
    return '> VIRTUAL_INPUT';
  }

  function openKeyboard(input, triggerBtn) {
    createPanel();

    if (activeTrigger && activeTrigger !== triggerBtn) {
      activeTrigger.classList.remove('active');
    }

    activeInput = input;
    activeTrigger = triggerBtn;
    if (activeTrigger) activeTrigger.classList.add('active');

    targetLabel.textContent = getFieldLabel(input);
    panel.style.display = 'block';
    panel.setAttribute('aria-hidden', 'false');

    requestAnimationFrame(function () {
      panel.classList.add('open');

      // Add bottom padding to body so page can scroll input above keyboard
      if (!savedBodyPaddingBottom) {
        savedBodyPaddingBottom = document.body.style.paddingBottom || '';
      }
      const panelHeight = panel.offsetHeight || 240;
      document.body.style.paddingBottom = panelHeight + 24 + 'px';

      // Ensure the active input stays visible above the keyboard
      const rect = input.getBoundingClientRect();
      const visibleBottom = window.innerHeight - panelHeight - 16;
      if (rect.bottom > visibleBottom || rect.top < 16) {
        input.scrollIntoView({ behavior: 'smooth', block: 'center' });
      }
      try {
        input.focus({ preventScroll: true });
      } catch (_) {}
    });
  }

  function closeKeyboard() {
    if (!panel || !panel.classList.contains('open')) return;
    panel.classList.remove('open');
    panel.setAttribute('aria-hidden', 'true');
    if (activeTrigger) {
      activeTrigger.classList.remove('active');
    }
    document.body.style.paddingBottom = savedBodyPaddingBottom;
    savedBodyPaddingBottom = '';
    const lastInput = activeInput;
    activeInput = null;
    activeTrigger = null;
    setTimeout(function () {
      if (panel && !panel.classList.contains('open')) {
        panel.style.display = 'none';
      }
    }, 230);
    if (lastInput) {
      try {
        lastInput.focus({ preventScroll: true });
      } catch (_) {}
    }
  }

  function attachToInput(input) {
    if (!isEligibleInput(input) || input.dataset.vkbdWrapped === '1') return;
    input.dataset.vkbdWrapped = '1';
    input.classList.add('vkbd-attached');

    const wrap = document.createElement('div');
    wrap.className = 'vkbd-input-wrap';

    // Preserve inline max-width / width constraints on the wrapper so desktop layout stays identical
    if (input.style.maxWidth) {
      wrap.style.maxWidth = input.style.maxWidth;
    }

    const parent = input.parentNode;
    parent.insertBefore(wrap, input);
    wrap.appendChild(input);

    const btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'vkbd-trigger-btn';
    btn.setAttribute('aria-label', 'Open on-screen keyboard for this field');
    btn.title = 'On-screen keyboard';
    btn.innerHTML = KEYBOARD_SVG;

    btn.addEventListener('click', function (e) {
      e.preventDefault();
      e.stopPropagation();
      if (activeInput === input && panel && panel.classList.contains('open')) {
        closeKeyboard();
      } else {
        openKeyboard(input, btn);
      }
    });

    wrap.appendChild(btn);
  }

  function scanInputs(root) {
    const scope = root || document;
    const inputs = scope.querySelectorAll('input');
    inputs.forEach(attachToInput);
  }

  document.addEventListener('DOMContentLoaded', function () {
    scanInputs(document);

    // Watch for dynamically added inputs
    if (typeof MutationObserver !== 'undefined') {
      const observer = new MutationObserver(function (mutations) {
        mutations.forEach(function (m) {
          m.addedNodes.forEach(function (node) {
            if (node.nodeType !== 1) return;
            if (node.tagName === 'INPUT') attachToInput(node);
            else if (node.querySelectorAll) scanInputs(node);
          });
        });
      });
      observer.observe(document.body, { childList: true, subtree: true });
    }

    // Close on Escape
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && panel && panel.classList.contains('open')) {
        closeKeyboard();
      }
    });

    // Close on outside click
    document.addEventListener('click', function (e) {
      if (!panel || !panel.classList.contains('open')) return;
      if (panel.contains(e.target)) return;
      if (e.target.closest && e.target.closest('.vkbd-trigger-btn')) return;
      if (e.target === activeInput) return;
      closeKeyboard();
    });
  });
})();
