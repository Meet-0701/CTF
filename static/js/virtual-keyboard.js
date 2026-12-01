/**
 * Universal On-Screen Virtual Keyboard (Terminal Noir Theme)
 * - Automatic device detection (mobile/touch only — never loads on desktop/laptop).
 * - No manual trigger icons; auto-opens on input focus.
 * - Full PC-style QWERTY layout with Shift, Caps Lock, Backspace, Enter/Done, Space.
 */
(function () {
  'use strict';

  function isMobileDevice() {
    var hasTouch =
      (typeof navigator.maxTouchPoints === 'number' && navigator.maxTouchPoints > 0) ||
      ('ontouchstart' in window) ||
      (window.matchMedia && window.matchMedia('(pointer: coarse)').matches);
    if (!hasTouch) return false;

    var uaMobile = false;
    if (navigator.userAgentData && typeof navigator.userAgentData.mobile === 'boolean') {
      uaMobile = navigator.userAgentData.mobile;
    } else {
      uaMobile = /Android|webOS|iPhone|iPad|iPod|BlackBerry|IEMobile|Opera Mini|Mobile|Tablet|Silk|Kindle/i.test(
        navigator.userAgent || ''
      );
    }

    var narrowViewport = window.innerWidth <= 1024;
    var result = Boolean(hasTouch && (uaMobile || narrowViewport));
    console.log('[vkbd] isMobile:', result, {
      hasTouch: hasTouch,
      maxTouchPoints: navigator.maxTouchPoints,
      uaMobile: uaMobile,
      width: window.innerWidth
    });
    return result;
  }

  // Exit immediately on desktop/laptop — zero DOM, zero listeners, physical keyboard only
  if (!isMobileDevice()) return;

  // PC-style QWERTY rows: [normal, shifted] for dual keys, or action token strings
  var ROWS = [
    [
      ['`', '~'], ['1', '!'], ['2', '@'], ['3', '#'], ['4', '$'], ['5', '%'],
      ['6', '^'], ['7', '&'], ['8', '*'], ['9', '('], ['0', ')'], ['-', '_'],
      ['=', '+'], { token: 'BACKSPACE', label: '⌫', cls: 'vkbd-key-fn vkbd-key-bksp', aria: 'Backspace' }
    ],
    [
      'q', 'w', 'e', 'r', 't', 'y', 'u', 'i', 'o', 'p',
      ['[', '{'], [']', '}'], ['\\', '|']
    ],
    [
      { token: 'CAPS', label: 'CAPS', cls: 'vkbd-key-fn vkbd-key-caps', aria: 'Caps Lock' },
      'a', 's', 'd', 'f', 'g', 'h', 'j', 'k', 'l',
      [';', ':'], ["'", '"'],
      { token: 'DONE', label: 'ENTER ↵', cls: 'vkbd-key-done vkbd-key-enter', aria: 'Done typing' }
    ],
    [
      { token: 'SHIFT', label: '⇧ SHIFT', cls: 'vkbd-key-fn vkbd-key-shift', aria: 'Shift' },
      'z', 'x', 'c', 'v', 'b', 'n', 'm',
      [',', '<'], ['.', '>'], ['/', '?'],
      { token: 'SHIFT', label: '⇧', cls: 'vkbd-key-fn vkbd-key-shift-r', aria: 'Shift' }
    ],
    [
      { token: '{', label: '{', cls: 'vkbd-key-flag', aria: 'Left brace' },
      { token: '}', label: '}', cls: 'vkbd-key-flag', aria: 'Right brace' },
      { token: '_', label: '_', cls: 'vkbd-key-flag', aria: 'Underscore' },
      { token: 'SPACE', label: 'SPACE', cls: 'vkbd-key-space', aria: 'Space' },
      { token: '-', label: '-', cls: 'vkbd-key-sym', aria: 'Hyphen' },
      { token: 'DONE', label: '✓ DONE', cls: 'vkbd-key-done', aria: 'Close keyboard' }
    ]
  ];

  var activeInput = null;
  var isShift = false;
  var isCaps = false;
  var panel = null;
  var rowsContainer = null;
  var targetLabel = null;
  var savedBodyPaddingBottom = '';
  var closeTimer = null;

  function isEligibleInput(el) {
    if (!el || el.tagName !== 'INPUT') return false;
    if (el.dataset.vkbd === 'false') return false;
    if (el.disabled || el.readOnly) return false;
    if (el.closest && el.closest('.vkbd-panel')) return false;
    var type = (el.getAttribute('type') || 'text').toLowerCase();
    if (el.dataset.vkbd === 'true') return true;
    return type === 'text' || type === 'password' || type === 'email' || type === 'tel' || type === 'search';
  }

  function createPanel() {
    if (panel) return panel;

    panel = document.createElement('div');
    panel.className = 'vkbd-panel vkbd-pc-layout';
    panel.setAttribute('role', 'dialog');
    panel.setAttribute('aria-label', 'On-screen PC virtual keyboard');
    panel.setAttribute('aria-hidden', 'true');

    var inner = document.createElement('div');
    inner.className = 'vkbd-inner';

    var topbar = document.createElement('div');
    topbar.className = 'vkbd-topbar';

    targetLabel = document.createElement('span');
    targetLabel.className = 'vkbd-target-label';
    targetLabel.textContent = '> VIRTUAL_INPUT';

    var closeBtn = document.createElement('button');
    closeBtn.type = 'button';
    closeBtn.className = 'vkbd-close-btn';
    closeBtn.setAttribute('aria-label', 'Close virtual keyboard');
    closeBtn.textContent = '[X] CLOSE';
    closeBtn.addEventListener('click', function (e) {
      e.stopPropagation();
      closeKeyboard();
    });

    topbar.appendChild(targetLabel);
    topbar.appendChild(closeBtn);

    rowsContainer = document.createElement('div');
    rowsContainer.className = 'vkbd-rows';

    inner.appendChild(topbar);
    inner.appendChild(rowsContainer);
    panel.appendChild(inner);
    document.body.appendChild(panel);

    // Prevent stealing focus from active input when tapping keys
    panel.addEventListener('mousedown', function (e) {
      if (e.target.closest && e.target.closest('button')) e.preventDefault();
    });
    panel.addEventListener('touchstart', function (e) {
      if (e.target.closest && e.target.closest('button')) {
        // Keep focus on activeInput; trigger click cleanly without blur
      }
    }, { passive: true });

    renderKeys();
    return panel;
  }

  function renderKeys() {
    if (!rowsContainer) return;
    rowsContainer.innerHTML = '';

    ROWS.forEach(function (row) {
      var rowEl = document.createElement('div');
      rowEl.className = 'vkbd-row';

      row.forEach(function (item) {
        var btn = document.createElement('button');
        btn.type = 'button';

        if (typeof item === 'string') {
          var upper = (isShift !== isCaps); // XOR: Shift inverts Caps Lock for letters
          var ch = upper ? item.toUpperCase() : item;
          btn.className = 'vkbd-key';
          btn.textContent = ch;
          btn.dataset.token = item;
          btn.dataset.kind = 'alpha';
        } else if (Array.isArray(item)) {
          var primary = isShift ? item[1] : item[0];
          var secondary = isShift ? item[0] : item[1];
          btn.className = 'vkbd-key vkbd-key-dual';
          btn.dataset.normal = item[0];
          btn.dataset.shifted = item[1];
          btn.dataset.kind = 'dual';

          var secSpan = document.createElement('span');
          secSpan.className = 'vkbd-sub';
          secSpan.textContent = secondary;
          var priSpan = document.createElement('span');
          priSpan.className = 'vkbd-main';
          priSpan.textContent = primary;

          btn.appendChild(secSpan);
          btn.appendChild(priSpan);
        } else {
          btn.className = 'vkbd-key ' + (item.cls || '');
          btn.textContent = item.label;
          btn.dataset.token = item.token;
          btn.dataset.kind = 'special';
          if (item.aria) btn.setAttribute('aria-label', item.aria);
          if (item.token === 'SHIFT' && isShift) btn.classList.add('active');
          if (item.token === 'CAPS' && isCaps) btn.classList.add('active');
        }

        btn.addEventListener('click', function (e) {
          e.preventDefault();
          e.stopPropagation();
          handleButtonPress(btn);
        });

        rowEl.appendChild(btn);
      });

      rowsContainer.appendChild(rowEl);
    });
  }

  function handleButtonPress(btn) {
    var kind = btn.dataset.kind;
    var token = btn.dataset.token;

    if (kind === 'special') {
      if (token === 'DONE') {
        closeKeyboard();
        return;
      }
      if (token === 'SHIFT') {
        isShift = !isShift;
        renderKeys();
        return;
      }
      if (token === 'CAPS') {
        isCaps = !isCaps;
        renderKeys();
        return;
      }
      if (token === 'BACKSPACE') {
        applyBackspace();
        return;
      }
      if (token === 'SPACE') {
        insertText(' ');
        return;
      }
      insertText(token);
      return;
    }

    if (kind === 'dual') {
      var ch = isShift ? btn.dataset.shifted : btn.dataset.normal;
      insertText(ch);
      if (isShift) {
        isShift = false;
        renderKeys();
      }
      return;
    }

    if (kind === 'alpha') {
      var upper = (isShift !== isCaps);
      var letter = upper ? token.toUpperCase() : token;
      insertText(letter);
      if (isShift) {
        isShift = false;
        renderKeys();
      }
    }
  }

  function getSelectionRange(input) {
    var val = input.value || '';
    var start = val.length;
    var end = val.length;
    try {
      if (typeof input.selectionStart === 'number') {
        start = input.selectionStart;
        end = input.selectionEnd;
      }
    } catch (_) {
      start = val.length;
      end = val.length;
    }
    return { val: val, start: start, end: end };
  }

  function applyBackspace() {
    if (!activeInput) return;
    var sel = getSelectionRange(activeInput);
    if (sel.start !== sel.end) {
      activeInput.value = sel.val.slice(0, sel.start) + sel.val.slice(sel.end);
      setCursor(activeInput, sel.start);
    } else if (sel.start > 0) {
      activeInput.value = sel.val.slice(0, sel.start - 1) + sel.val.slice(sel.end);
      setCursor(activeInput, sel.start - 1);
    }
    dispatchInputEvents(activeInput);
  }

  function insertText(ch) {
    if (!activeInput) return;
    var sel = getSelectionRange(activeInput);
    activeInput.value = sel.val.slice(0, sel.start) + ch + sel.val.slice(sel.end);
    setCursor(activeInput, sel.start + ch.length);
    dispatchInputEvents(activeInput);
  }

  function dispatchInputEvents(input) {
    input.dispatchEvent(new Event('input', { bubbles: true }));
    input.dispatchEvent(new Event('change', { bubbles: true }));
  }

  function setCursor(input, pos) {
    try {
      input.focus({ preventScroll: true });
      if (typeof input.setSelectionRange === 'function') {
        input.setSelectionRange(pos, pos);
      }
    } catch (_) {}
  }

  function getFieldLabel(input) {
    if (input.id) {
      var lbl = document.querySelector('label[for="' + CSS.escape(input.id) + '"]');
      if (lbl && lbl.textContent.trim()) return '> ' + lbl.textContent.trim();
    }
    if (input.placeholder) return '> ' + input.placeholder;
    if (input.name) return '> ' + input.name.toUpperCase();
    return '> VIRTUAL_INPUT';
  }

  function openKeyboard(input) {
    if (closeTimer) {
      clearTimeout(closeTimer);
      closeTimer = null;
    }
    createPanel();

    activeInput = input;
    targetLabel.textContent = getFieldLabel(input);
    panel.style.display = 'block';
    panel.setAttribute('aria-hidden', 'false');

    requestAnimationFrame(function () {
      panel.classList.add('open');

      if (!savedBodyPaddingBottom) {
        savedBodyPaddingBottom = document.body.style.paddingBottom || '';
      }
      var panelHeight = panel.offsetHeight || 260;
      document.body.style.paddingBottom = panelHeight + 24 + 'px';

      var rect = input.getBoundingClientRect();
      var visibleBottom = window.innerHeight - panelHeight - 16;
      if (rect.bottom > visibleBottom || rect.top < 16) {
        input.scrollIntoView({ behavior: 'smooth', block: 'center' });
      }
    });
  }

  function closeKeyboard() {
    if (!panel || !panel.classList.contains('open')) return;
    panel.classList.remove('open');
    panel.setAttribute('aria-hidden', 'true');
    document.body.style.paddingBottom = savedBodyPaddingBottom;
    savedBodyPaddingBottom = '';
    activeInput = null;
    closeTimer = setTimeout(function () {
      if (panel && !panel.classList.contains('open')) {
        panel.style.display = 'none';
      }
    }, 230);
  }

  function attachToInput(input) {
    if (!isEligibleInput(input) || input.dataset.vkbdAttached === '1') return;
    input.dataset.vkbdAttached = '1';
    input.setAttribute('inputmode', 'none');
  }

  function scanInputs(root) {
    var scope = root || document;
    var inputs = scope.querySelectorAll('input');
    inputs.forEach(attachToInput);
  }

  document.addEventListener('DOMContentLoaded', function () {
    scanInputs(document);

    if (typeof MutationObserver !== 'undefined') {
      var observer = new MutationObserver(function (mutations) {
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

    // Event delegation: catches ALL existing and dynamically-added inputs on focus
    document.addEventListener('focusin', function (e) {
      if (isEligibleInput(e.target)) {
        attachToInput(e.target);
        openKeyboard(e.target);
      }
    });

    // Also reopen if user taps an already-focused input after closing the keyboard
    document.addEventListener('click', function (e) {
      if (isEligibleInput(e.target)) {
        attachToInput(e.target);
        if (!panel || !panel.classList.contains('open') || activeInput !== e.target) {
          openKeyboard(e.target);
        }
        return;
      }
      if (!panel || !panel.classList.contains('open')) return;
      if (panel.contains(e.target)) return;
      closeKeyboard();
    });

    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && panel && panel.classList.contains('open')) {
        closeKeyboard();
      }
    });
  });
})();
