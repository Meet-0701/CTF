/**
 * Universal On-Screen Full PC QWERTY Virtual Keyboard (Terminal Noir Theme)
 * - Runs device detection once on DOMContentLoaded.
 * - Mobile/touch only: builds panel DOM once, uses delegated focusin on document.
 * - Desktop/non-touch: exits immediately, zero DOM or listeners attached.
 */
(function () {
  'use strict';

  console.log('VKBD script loaded');

  function isMobileDevice() {
    var hasTouch =
      (typeof navigator.maxTouchPoints === 'number' && navigator.maxTouchPoints > 0) ||
      ('ontouchstart' in window);
    var mobileUA = /Android|iPhone|iPad|iPod|Mobile/i.test(navigator.userAgent || '');
    var narrowViewport = window.innerWidth <= 900;
    return Boolean(hasTouch && (mobileUA || narrowViewport));
  }

  // Full 5-row PC QWERTY layout
  var ROWS = [
    // Row 1: ` 1 2 3 4 5 6 7 8 9 0 - = Backspace
    [
      ['`', '~'], ['1', '!'], ['2', '@'], ['3', '#'], ['4', '$'], ['5', '%'],
      ['6', '^'], ['7', '&'], ['8', '*'], ['9', '('], ['0', ')'], ['-', '_'],
      ['=', '+'], { token: 'BACKSPACE', label: '⌫', cls: 'vkbd-key-fn vkbd-key-bksp', aria: 'Backspace' }
    ],
    // Row 2: Tab q w e r t y u i o p [ ] \
    [
      { token: 'TAB', label: 'TAB', cls: 'vkbd-key-fn vkbd-key-tab', aria: 'Next field' },
      'q', 'w', 'e', 'r', 't', 'y', 'u', 'i', 'o', 'p',
      ['[', '{'], [']', '}'], ['\\', '|']
    ],
    // Row 3: Caps a s d f g h j k l ; ' Enter
    [
      { token: 'CAPS', label: 'CAPS', cls: 'vkbd-key-fn vkbd-key-caps', aria: 'Caps Lock' },
      'a', 's', 'd', 'f', 'g', 'h', 'j', 'k', 'l',
      [';', ':'], ["'", '"'],
      { token: 'DONE', label: 'ENTER ↵', cls: 'vkbd-key-done vkbd-key-enter', aria: 'Enter / Done' }
    ],
    // Row 4: Shift z x c v b n m , . / Shift
    [
      { token: 'SHIFT', label: '⇧ SHIFT', cls: 'vkbd-key-fn vkbd-key-shift', aria: 'Shift' },
      'z', 'x', 'c', 'v', 'b', 'n', 'm',
      [',', '<'], ['.', '>'], ['/', '?'],
      { token: 'SHIFT', label: '⇧ SHIFT', cls: 'vkbd-key-fn vkbd-key-shift', aria: 'Shift' }
    ],
    // Row 5: Shift/Caps state indicator + Space bar + Done
    [
      { token: 'STATUS', label: 'LOWER', cls: 'vkbd-key-status', aria: 'Shift and Caps state' },
      { token: 'SPACE', label: 'SPACE', cls: 'vkbd-key-space', aria: 'Space' },
      { token: 'DONE', label: '✓ DONE', cls: 'vkbd-key-done vkbd-key-done-btn', aria: 'Close keyboard' }
    ]
  ];

  var INPUT_SELECTOR = 'input[type="text"], input[type="password"], input[type="email"], input[type="tel"], input[type="search"], input:not([type])';

  var activeInput = null;
  var isShift = false;
  var isCaps = false;
  var panel = null;
  var rowsContainer = null;
  var targetLabel = null;
  var savedBodyPaddingBottom = '';
  var closeTimer = null;
  var lastTouchAt = 0;

  function isEligibleInput(el) {
    if (!el || el.tagName !== 'INPUT') return false;
    if (!el.matches || !el.matches(INPUT_SELECTOR)) return false;
    if (el.dataset && el.dataset.vkbd === 'false') return false;
    if (el.disabled || el.readOnly) return false;
    if (el.closest && el.closest('.vkbd-panel')) return false;
    return true;
  }

  function buildPanel() {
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
    closeBtn.addEventListener('mousedown', function (e) { e.preventDefault(); });
    closeBtn.addEventListener('click', function (e) {
      e.stopPropagation();
      closeVirtualKeyboard();
    });

    topbar.appendChild(targetLabel);
    topbar.appendChild(closeBtn);

    rowsContainer = document.createElement('div');
    rowsContainer.className = 'vkbd-rows';

    inner.appendChild(topbar);
    inner.appendChild(rowsContainer);
    panel.appendChild(inner);
    document.body.appendChild(panel);

    // Prevent input blur when tapping/clicking keyboard buttons
    panel.addEventListener('mousedown', function (e) {
      if (e.target.closest && e.target.closest('button')) {
        e.preventDefault();
      }
    });

    renderKeys();
    return panel;
  }

  function getStatusText() {
    if (isShift && isCaps) return 'SHIFT+CAPS';
    if (isShift) return 'SHIFT: ON';
    if (isCaps) return 'CAPS: ON';
    return 'LOWER';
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
          var upper = (isShift !== isCaps);
          btn.className = 'vkbd-key';
          btn.textContent = upper ? item.toUpperCase() : item;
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
          btn.textContent = item.token === 'STATUS' ? getStatusText() : item.label;
          btn.dataset.token = item.token;
          btn.dataset.kind = 'special';
          if (item.aria) btn.setAttribute('aria-label', item.aria);
          if (item.token === 'SHIFT' && isShift) btn.classList.add('active');
          if (item.token === 'CAPS' && isCaps) btn.classList.add('active');
          if (item.token === 'STATUS' && (isShift || isCaps)) btn.classList.add('active');
        }

        // Prevent input blur on touchstart and handle touch tap cleanly
        btn.addEventListener('touchstart', function (e) {
          e.preventDefault();
          e.stopPropagation();
          btn.classList.add('pressed');
        }, { passive: false });

        btn.addEventListener('touchend', function (e) {
          e.preventDefault();
          e.stopPropagation();
          btn.classList.remove('pressed');
          lastTouchAt = Date.now();
          handleButtonPress(btn);
        }, { passive: false });

        btn.addEventListener('touchcancel', function () {
          btn.classList.remove('pressed');
        });

        btn.addEventListener('click', function (e) {
          e.preventDefault();
          e.stopPropagation();
          // Skip synthetic click right after touchend
          if (Date.now() - lastTouchAt < 450) return;
          handleButtonPress(btn);
        });

        rowEl.appendChild(btn);
      });

      rowsContainer.appendChild(rowEl);
    });
  }

  function focusNextInput() {
    if (!activeInput) return;
    var all = Array.prototype.slice.call(document.querySelectorAll(INPUT_SELECTOR)).filter(function (el) {
      return isEligibleInput(el) && el.offsetParent !== null;
    });
    var idx = all.indexOf(activeInput);
    if (idx !== -1 && idx + 1 < all.length) {
      all[idx + 1].focus();
    }
  }

  function handleButtonPress(btn) {
    var kind = btn.dataset.kind;
    var token = btn.dataset.token;

    if (kind === 'special') {
      if (token === 'STATUS') return;
      if (token === 'DONE') {
        closeVirtualKeyboard();
        return;
      }
      if (token === 'TAB') {
        focusNextInput();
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

  function openVirtualKeyboard(inputEl) {
    if (!panel) buildPanel();
    if (closeTimer) {
      clearTimeout(closeTimer);
      closeTimer = null;
    }

    if (inputEl.getAttribute('inputmode') !== 'none') {
      inputEl.setAttribute('inputmode', 'none');
    }

    activeInput = inputEl;
    targetLabel.textContent = getFieldLabel(inputEl);
    panel.style.display = 'block';
    panel.setAttribute('aria-hidden', 'false');

    requestAnimationFrame(function () {
      panel.classList.add('open');

      if (!savedBodyPaddingBottom) {
        savedBodyPaddingBottom = document.body.style.paddingBottom || '';
      }
      var panelHeight = panel.offsetHeight || 260;
      document.body.style.paddingBottom = panelHeight + 24 + 'px';

      var rect = inputEl.getBoundingClientRect();
      var visibleBottom = window.innerHeight - panelHeight - 16;
      if (rect.bottom > visibleBottom || rect.top < 16) {
        inputEl.scrollIntoView({ behavior: 'smooth', block: 'center' });
      }
    });
  }

  function closeVirtualKeyboard() {
    var prevInput = activeInput;
    activeInput = null;

    if (panel && panel.classList.contains('open')) {
      panel.classList.remove('open');
      panel.setAttribute('aria-hidden', 'true');
      document.body.style.paddingBottom = savedBodyPaddingBottom;
      savedBodyPaddingBottom = '';
      closeTimer = setTimeout(function () {
        if (panel && !panel.classList.contains('open')) {
          panel.style.display = 'none';
        }
      }, 230);
    }

    if (prevInput && typeof prevInput.blur === 'function') {
      try { prevInput.blur(); } catch (_) {}
    }
  }

  function initVirtualKeyboard() {
    var result = isMobileDevice();
    console.log('isMobileDevice result:', result);
    if (!result) return;

    buildPanel();

    // Prevent native OS keyboard before focus fires on mobile touch
    document.addEventListener('touchstart', function (e) {
      if (isEligibleInput(e.target) && e.target.getAttribute('inputmode') !== 'none') {
        e.target.setAttribute('inputmode', 'none');
      }
    }, { passive: true, capture: true });

    // Single delegated focusin listener for all static + dynamic inputs
    document.addEventListener('focusin', function (e) {
      if (isEligibleInput(e.target)) {
        console.log('Input focused:', e.target);
        openVirtualKeyboard(e.target);
      }
    });

    // Click outside panel & active input closes; tapping an eligible input opens/reopens
    document.addEventListener('click', function (e) {
      if (isEligibleInput(e.target)) {
        if (!panel || !panel.classList.contains('open') || activeInput !== e.target) {
          openVirtualKeyboard(e.target);
        }
        return;
      }
      if (!panel || !panel.classList.contains('open')) return;
      if (panel.contains(e.target)) return;
      if (e.target === activeInput) return;
      closeVirtualKeyboard();
    });

    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && panel && panel.classList.contains('open')) {
        closeVirtualKeyboard();
      }
    });
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initVirtualKeyboard);
  } else {
    initVirtualKeyboard();
  }
})();
