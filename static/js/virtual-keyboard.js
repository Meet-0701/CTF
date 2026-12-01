/**
 * Universal On-Screen Complete Laptop QWERTY Virtual Keyboard (Terminal Noir Theme)
 * - Automatic device detection (mobile/touch only — never loads on desktop/laptop).
 * - Pure event delegation on document (focusin / touchstart / click).
 * - 3 switchable panels: ABC (Main QWERTY), NAV (Navigation cluster), 123 (Numpad).
 */
(function () {
  'use strict';

  function isMobileDevice() {
    var hasTouch =
      (typeof navigator.maxTouchPoints === 'number' && navigator.maxTouchPoints > 0) ||
      ('ontouchstart' in window);
    var mobileUA = /Android|iPhone|iPad|iPod|Mobile/i.test(navigator.userAgent || '');
    var narrowViewport = window.innerWidth <= 900;
    return Boolean(hasTouch && (mobileUA || narrowViewport));
  }

  // Panel 1: Main ThinkPad-style QWERTY rows
  var MAIN_ROWS = [
    // Row 0: Esc | Tab | Shift/Caps status indicator (F1-F12 omitted per text-input scope)
    [
      { token: 'NOOP', label: 'ESC', cls: 'vkbd-key-fn vkbd-key-esc', aria: 'Escape (decorative)' },
      { token: 'TAB', label: 'TAB ⇥', cls: 'vkbd-key-fn vkbd-key-tab0', aria: 'Next field' },
      { token: 'STATUS', label: 'LOWER', cls: 'vkbd-key-status', aria: 'Shift and Caps state' }
    ],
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
    // Row 5: Ctrl | Win | Alt | Space | AltGr | Ctrl | Done
    [
      { token: 'NOOP', label: 'CTRL', cls: 'vkbd-key-fn vkbd-key-mod', aria: 'Control (decorative)' },
      { token: 'NOOP', label: 'WIN', cls: 'vkbd-key-fn vkbd-key-mod', aria: 'Windows (decorative)' },
      { token: 'NOOP', label: 'ALT', cls: 'vkbd-key-fn vkbd-key-mod', aria: 'Alt (decorative)' },
      { token: 'SPACE', label: 'SPACE', cls: 'vkbd-key-space', aria: 'Space' },
      { token: 'NOOP', label: 'ALTGR', cls: 'vkbd-key-fn vkbd-key-mod', aria: 'AltGr (decorative)' },
      { token: 'NOOP', label: 'CTRL', cls: 'vkbd-key-fn vkbd-key-mod', aria: 'Control (decorative)' },
      { token: 'DONE', label: '✓ DONE', cls: 'vkbd-key-done vkbd-key-done-btn', aria: 'Close keyboard' }
    ]
  ];

  // Panel 2: Navigation Cluster (4 rows x 3 cols)
  // Up/Down move cursor to start/end of single-line input as a practical stand-in.
  var NAV_KEYS = [
    { token: 'NOOP', label: 'INS', cls: 'vkbd-key-fn', aria: 'Insert (decorative)' },
    { token: 'HOME', label: 'HOME', cls: 'vkbd-key-fn', aria: 'Move cursor to start' },
    { token: 'NOOP', label: 'PGUP', cls: 'vkbd-key-fn', aria: 'Page Up (decorative)' },

    { token: 'DELETE', label: 'DEL ⌦', cls: 'vkbd-key-fn vkbd-key-del', aria: 'Delete next character' },
    { token: 'END', label: 'END', cls: 'vkbd-key-fn', aria: 'Move cursor to end' },
    { token: 'NOOP', label: 'PGDN', cls: 'vkbd-key-fn', aria: 'Page Down (decorative)' },

    { token: 'BLANK', label: '', cls: 'vkbd-key-blank' },
    { token: 'UP', label: '↑', cls: 'vkbd-key-nav', aria: 'Move cursor to start' },
    { token: 'BLANK', label: '', cls: 'vkbd-key-blank' },

    { token: 'LEFT', label: '←', cls: 'vkbd-key-nav', aria: 'Move cursor left' },
    { token: 'DOWN', label: '↓', cls: 'vkbd-key-nav', aria: 'Move cursor to end' },
    { token: 'RIGHT', label: '→', cls: 'vkbd-key-nav', aria: 'Move cursor right' }
  ];

  // Panel 3: Numpad Cluster (CSS Grid 4 cols x 5 rows)
  var NUMPAD_KEYS = [
    { token: 'NUMLOCK', label: 'NUM', cls: 'vkbd-key-fn', aria: 'Num Lock (visual toggle)' },
    { token: 'CHAR', char: '/', label: '/' },
    { token: 'CHAR', char: '*', label: '*' },
    { token: 'CHAR', char: '-', label: '-' },

    { token: 'CHAR', char: '7', label: '7' },
    { token: 'CHAR', char: '8', label: '8' },
    { token: 'CHAR', char: '9', label: '9' },
    { token: 'CHAR', char: '+', label: '+', cls: 'vkbd-num-plus' },

    { token: 'CHAR', char: '4', label: '4' },
    { token: 'CHAR', char: '5', label: '5' },
    { token: 'CHAR', char: '6', label: '6' },

    { token: 'CHAR', char: '1', label: '1' },
    { token: 'CHAR', char: '2', label: '2' },
    { token: 'CHAR', char: '3', label: '3' },
    { token: 'DONE', label: 'ENTER ↵', cls: 'vkbd-key-done vkbd-num-enter', aria: 'Done typing' },

    { token: 'CHAR', char: '0', label: '0', cls: 'vkbd-num-zero' },
    { token: 'CHAR', char: '.', label: '.' }
  ];

  var INPUT_SELECTOR = 'input[type="text"], input[type="password"], input[type="email"], input[type="tel"], input[type="search"], input:not([type])';

  var activeInput = null;
  var activePanelTab = 'MAIN'; // 'MAIN' | 'NAV' | 'NUMPAD'
  var isShift = false;
  var isCaps = false;
  var isNumLock = true;
  var panel = null;
  var rowsContainer = null;
  var targetLabel = null;
  var tabButtons = {};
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

  function wireKeyEvents(btn) {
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
      if (Date.now() - lastTouchAt < 450) return;
      handleButtonPress(btn);
    });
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

    // Panel switch tabs + Done button (fixed in topbar across all panels)
    var controls = document.createElement('div');
    controls.className = 'vkbd-topbar-controls';

    var tabsDef = [
      { id: 'MAIN', label: 'ABC' },
      { id: 'NAV', label: 'NAV' },
      { id: 'NUMPAD', label: '123' }
    ];
    tabsDef.forEach(function (t) {
      var tabBtn = document.createElement('button');
      tabBtn.type = 'button';
      tabBtn.className = 'vkbd-tab-btn';
      tabBtn.textContent = t.label;
      tabBtn.dataset.tab = t.id;
      tabBtn.addEventListener('mousedown', function (e) { e.preventDefault(); });
      tabBtn.addEventListener('touchstart', function (e) {
        e.preventDefault();
        e.stopPropagation();
      }, { passive: false });
      tabBtn.addEventListener('touchend', function (e) {
        e.preventDefault();
        e.stopPropagation();
        lastTouchAt = Date.now();
        switchTab(t.id);
      }, { passive: false });
      tabBtn.addEventListener('click', function (e) {
        e.preventDefault();
        e.stopPropagation();
        if (Date.now() - lastTouchAt < 450) return;
        switchTab(t.id);
      });
      tabButtons[t.id] = tabBtn;
      controls.appendChild(tabBtn);
    });

    var closeBtn = document.createElement('button');
    closeBtn.type = 'button';
    closeBtn.className = 'vkbd-close-btn';
    closeBtn.setAttribute('aria-label', 'Close virtual keyboard');
    closeBtn.textContent = '✓ DONE';
    closeBtn.addEventListener('mousedown', function (e) { e.preventDefault(); });
    closeBtn.addEventListener('touchstart', function (e) { e.preventDefault(); e.stopPropagation(); }, { passive: false });
    closeBtn.addEventListener('touchend', function (e) {
      e.preventDefault();
      e.stopPropagation();
      lastTouchAt = Date.now();
      closeVirtualKeyboard();
    }, { passive: false });
    closeBtn.addEventListener('click', function (e) {
      e.stopPropagation();
      if (Date.now() - lastTouchAt < 450) return;
      closeVirtualKeyboard();
    });
    controls.appendChild(closeBtn);

    topbar.appendChild(targetLabel);
    topbar.appendChild(controls);

    rowsContainer = document.createElement('div');
    rowsContainer.className = 'vkbd-rows';

    inner.appendChild(topbar);
    inner.appendChild(rowsContainer);
    panel.appendChild(inner);
    document.body.appendChild(panel);

    panel.addEventListener('mousedown', function (e) {
      if (e.target.closest && e.target.closest('button')) e.preventDefault();
    });

    renderActivePanel();
    return panel;
  }

  function switchTab(tabId) {
    activePanelTab = tabId;
    renderActivePanel();
    if (activeInput) {
      try { activeInput.focus({ preventScroll: true }); } catch (_) {}
    }
  }

  function updateTabHighlights() {
    Object.keys(tabButtons).forEach(function (id) {
      if (id === activePanelTab) tabButtons[id].classList.add('active');
      else tabButtons[id].classList.remove('active');
    });
  }

  function getStatusText() {
    if (isShift && isCaps) return 'SHIFT+CAPS';
    if (isShift) return 'SHIFT: ON';
    if (isCaps) return 'CAPS: ON';
    return 'LOWER';
  }

  function renderActivePanel() {
    if (!rowsContainer) return;
    updateTabHighlights();
    rowsContainer.innerHTML = '';
    rowsContainer.className = 'vkbd-rows';

    if (activePanelTab === 'MAIN') renderMainPanel();
    else if (activePanelTab === 'NAV') renderNavPanel();
    else if (activePanelTab === 'NUMPAD') renderNumpadPanel();
  }

  function renderMainPanel() {
    MAIN_ROWS.forEach(function (row) {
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

        wireKeyEvents(btn);
        rowEl.appendChild(btn);
      });

      rowsContainer.appendChild(rowEl);
    });
  }

  function renderNavPanel() {
    var grid = document.createElement('div');
    grid.className = 'vkbd-nav-grid';

    NAV_KEYS.forEach(function (item) {
      if (item.token === 'BLANK') {
        var spacer = document.createElement('div');
        spacer.className = 'vkbd-key-blank';
        grid.appendChild(spacer);
        return;
      }
      var btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'vkbd-key ' + (item.cls || '');
      btn.textContent = item.label;
      btn.dataset.token = item.token;
      btn.dataset.kind = 'special';
      if (item.aria) btn.setAttribute('aria-label', item.aria);
      wireKeyEvents(btn);
      grid.appendChild(btn);
    });

    rowsContainer.appendChild(grid);
  }

  function renderNumpadPanel() {
    var grid = document.createElement('div');
    grid.className = 'vkbd-numpad-grid';

    NUMPAD_KEYS.forEach(function (item) {
      var btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'vkbd-key ' + (item.cls || '');
      btn.textContent = item.label;
      btn.dataset.token = item.token;
      btn.dataset.kind = item.token === 'CHAR' ? 'numchar' : 'special';
      if (item.char) btn.dataset.char = item.char;
      if (item.aria) btn.setAttribute('aria-label', item.aria);
      if (item.token === 'NUMLOCK' && isNumLock) btn.classList.add('active');
      wireKeyEvents(btn);
      grid.appendChild(btn);
    });

    rowsContainer.appendChild(grid);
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

    if (kind === 'numchar') {
      insertText(btn.dataset.char || '');
      return;
    }

    if (kind === 'special') {
      if (token === 'STATUS' || token === 'NOOP') return;
      if (token === 'NUMLOCK') {
        isNumLock = !isNumLock;
        renderActivePanel();
        return;
      }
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
        renderActivePanel();
        return;
      }
      if (token === 'CAPS') {
        isCaps = !isCaps;
        renderActivePanel();
        return;
      }
      if (token === 'BACKSPACE') {
        applyBackspace();
        return;
      }
      if (token === 'DELETE') {
        applyDeleteForward();
        return;
      }
      if (token === 'LEFT') {
        moveCursorBy(-1);
        return;
      }
      if (token === 'RIGHT') {
        moveCursorBy(1);
        return;
      }
      if (token === 'HOME' || token === 'UP') {
        moveCursorTo(0);
        return;
      }
      if (token === 'END' || token === 'DOWN') {
        moveCursorTo(activeInput ? (activeInput.value || '').length : 0);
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
        renderActivePanel();
      }
      return;
    }

    if (kind === 'alpha') {
      var upper = (isShift !== isCaps);
      var letter = upper ? token.toUpperCase() : token;
      insertText(letter);
      if (isShift) {
        isShift = false;
        renderActivePanel();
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

  function moveCursorBy(delta) {
    if (!activeInput) return;
    var sel = getSelectionRange(activeInput);
    var nextPos = Math.max(0, Math.min(sel.val.length, sel.start + delta));
    setCursor(activeInput, nextPos);
  }

  function moveCursorTo(pos) {
    if (!activeInput) return;
    var len = (activeInput.value || '').length;
    setCursor(activeInput, Math.max(0, Math.min(len, pos)));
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

  function applyDeleteForward() {
    if (!activeInput) return;
    var sel = getSelectionRange(activeInput);
    if (sel.start !== sel.end) {
      activeInput.value = sel.val.slice(0, sel.start) + sel.val.slice(sel.end);
      setCursor(activeInput, sel.start);
    } else if (sel.start < sel.val.length) {
      activeInput.value = sel.val.slice(0, sel.start) + sel.val.slice(sel.start + 1);
      setCursor(activeInput, sel.start);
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

    var isNewOpen = !panel.classList.contains('open');
    activeInput = inputEl;
    targetLabel.textContent = getFieldLabel(inputEl);

    if (isNewOpen && activePanelTab !== 'MAIN') {
      activePanelTab = 'MAIN';
      renderActivePanel();
    }

    panel.style.display = 'block';
    panel.setAttribute('aria-hidden', 'false');

    requestAnimationFrame(function () {
      panel.classList.add('open');

      if (!savedBodyPaddingBottom) {
        savedBodyPaddingBottom = document.body.style.paddingBottom || '';
      }
      var panelHeight = panel.offsetHeight || 280;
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
    if (!isMobileDevice()) return;

    buildPanel();

    document.addEventListener('touchstart', function (e) {
      if (isEligibleInput(e.target) && e.target.getAttribute('inputmode') !== 'none') {
        e.target.setAttribute('inputmode', 'none');
      }
    }, { passive: true, capture: true });

    document.addEventListener('focusin', function (e) {
      if (isEligibleInput(e.target)) {
        openVirtualKeyboard(e.target);
      }
    });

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
