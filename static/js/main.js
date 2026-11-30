// Cyber Bureau Investigator CTF Client-Side Scripts

document.addEventListener('DOMContentLoaded', () => {
    try { initMatrixRain(); } catch (e) { console.error('[Matrix]', e); }
    try { initTypewriter(); } catch (e) { console.error('[Typewriter]', e); }
    try { initCountdown(); } catch (e) { console.error('[Countdown]', e); }
    try { setupChallengeModals(); } catch (e) { console.error('[Modals]', e); }
    try { initLockReveal(); } catch (e) { console.error('[LockReveal]', e); }
});

// Canvas falling glyph animation
function initMatrixRain() {
    const canvas = document.getElementById('matrix-canvas');
    if (!canvas) return;
    const ctx = canvas.getContext('2d');

    function resize() {
        canvas.width = window.innerWidth;
        canvas.height = window.innerHeight;
    }
    resize();
    window.addEventListener('resize', resize);

    const chars = "01010101010010101010101011100011001100101010110101010011010";
    const fontSize = 14;
    let columns = Math.floor(canvas.width / fontSize);
    let drops = [];

    function initDrops() {
        columns = Math.floor(canvas.width / fontSize);
        drops = [];
        for (let x = 0; x < columns; x++) {
            drops[x] = Math.random() * -100;
        }
    }
    initDrops();
    window.addEventListener('resize', initDrops);

    function draw() {
        ctx.fillStyle = 'rgba(7, 11, 18, 0.1)';
        ctx.fillRect(0, 0, canvas.width, canvas.height);

        // Fetch variable accent color from styles
        const style = getComputedStyle(document.body);
        const accentColor = style.getPropertyValue('--accent').trim() || '#00ffb2';
        
        ctx.fillStyle = accentColor;
        ctx.font = fontSize + 'px monospace';

        for (let i = 0; i < drops.length; i++) {
            const text = chars.charAt(Math.floor(Math.random() * chars.length));
            ctx.fillText(text, i * fontSize, drops[i] * fontSize);

            if (drops[i] * fontSize > canvas.height && Math.random() > 0.985) {
                drops[i] = 0;
            }
            drops[i]++;
        }
    }

    setInterval(draw, 35);
}

// Typewriter Text Effect
function initTypewriter() {
    const elements = document.querySelectorAll('.typewriter-text');
    elements.forEach(el => {
        const text = el.dataset.text || el.innerText;
        el.innerText = '';
        el.style.visibility = 'visible';
        let idx = 0;
        
        function type() {
            if (idx < text.length) {
                el.innerText += text.charAt(idx);
                idx++;
                setTimeout(type, 45);
            }
        }
        type();
    });
}

// Countdown Clock
function initCountdown() {
    const timerElement = document.getElementById('countdown-timer');
    if (!timerElement) return;

    const targetStr = timerElement.dataset.target;
    if (!targetStr) {
        timerElement.innerText = "CD: ERROR";
        return;
    }

    const targetTime = new Date(targetStr).getTime();

    function updateTimer() {
        const now = new Date().getTime();
        const diff = targetTime - now;

        if (diff <= 0) {
            timerElement.innerText = "STATUS: EVENT ENDED";
            timerElement.style.borderColor = "rgba(255, 59, 92, 0.5)";
            timerElement.style.color = "#ff3b5c";
            return;
        }

        const hours = Math.floor(diff / (1000 * 60 * 60));
        const minutes = Math.floor((diff % (1000 * 60 * 60)) / (1000 * 60));
        const seconds = Math.floor((diff % (1000 * 60)) / 1000);

        const hStr = String(hours).padStart(2, '0');
        const mStr = String(minutes).padStart(2, '0');
        const sStr = String(seconds).padStart(2, '0');

        timerElement.innerText = `CD: ${hStr}H ${mStr}M ${sStr}S`;
    }

    updateTimer();
    setInterval(updateTimer, 1000);
}

// Challenges Modal & AJAX Submission
function setupChallengeModals() {
    const cards = document.querySelectorAll('.challenge-card');
    const overlay = document.getElementById('challenge-modal-overlay');
    if (!overlay) return;

    cards.forEach(card => {
        card.addEventListener('click', () => {
            const id = card.dataset.id;
            const name = card.dataset.name;
            const category = card.dataset.category;
            const points = card.dataset.points;
            const desc = card.dataset.desc;
            const link = card.dataset.link;
            const solved = card.dataset.solved === 'true';
            
            document.getElementById('modal-challenge-id').value = id;
            document.getElementById('modal-title').innerText = name;
            document.getElementById('modal-category').className = `badge badge-${category.toLowerCase().replace(' ', '-')} monospace`;
            document.getElementById('modal-category').innerText = category;
            document.getElementById('modal-points').innerText = `${points} PTS`;
            document.getElementById('modal-desc').innerText = desc;
            
            const linkContainer = document.getElementById('modal-link-container');
            const nameMap = {
                "Hidden Welcome": "hidden-welcome",
                "Inspector General": "hidden-welcome",
                "Curious Robots": "curious-robots",
                "Strange Text": "strange-text",
                "Hidden Details": "hidden-details",
                "Ghost in the Pixels": "hidden-details",
                "Broken Login": "broken-login",
                "Hidden Archive": "hidden-archive",
                "Suspicious Script": "suspicious-script",
                "Vulnerable Search": "vulnerable-search",
                "Greeting Page": "greeting",
                "Upload Trick": "upload-trick",
                "Cookie Manipulation": "cookie-manipulation",
                "Caesar Cipher": "caesar-cipher",
                "Caesar's Shift": "caesar-cipher",
                "Hidden Admin Panel": "profile",
                "PCAP Analysis": "pcap-analysis",
                "Reverse Intro": "reverse-intro",
                "Crackme Level 1": "reverse-intro"
            };
            const endpoint = nameMap[name];
            let buttonsHtml = '';
            if (endpoint) {
                buttonsHtml += `<a href="/challenge-site/${endpoint}" target="_blank" class="btn-terminal monospace" style="text-decoration:none; margin-top:10px; margin-right:10px; display:inline-block; font-size: 0.8rem; padding: 6px 12px; border-color: var(--accent); color: var(--accent);">OPEN INVESTIGATION SITE &rarr;</a>`;
            }
            if (link) {
                buttonsHtml += `<a href="${link}" target="_blank" class="btn-terminal btn-secondary monospace" style="text-decoration:none; margin-top:10px; display:inline-block; font-size: 0.8rem; padding: 6px 12px;">RESOURCE / DOWNLOAD LINK</a>`;
            }
            linkContainer.innerHTML = buttonsHtml;
            
            const submitForm = document.getElementById('modal-submit-form');
            const solvedBanner = document.getElementById('modal-solved-banner');
            const flagInput = document.getElementById('modal-flag-input');
            const submitBtn = document.getElementById('modal-submit-btn');
            
            document.getElementById('modal-feedback').innerHTML = '';
            flagInput.value = '';
            
            // Restore form state
            flagInput.disabled = false;
            submitBtn.disabled = false;
            submitBtn.className = "btn-terminal";

            if (solved) {
                submitForm.style.display = 'none';
                solvedBanner.style.display = 'block';
            } else {
                submitForm.style.display = 'block';
                solvedBanner.style.display = 'none';
            }

            // Hints Population
            const hintsList = JSON.parse(card.dataset.hints || '[]');
            const hintsContainer = document.getElementById('modal-hints-container');
            hintsContainer.innerHTML = '';

            hintsList.forEach((hint) => {
                const hintDiv = document.createElement('div');
                hintDiv.className = 'hint-item monospace';
                
                if (hint.unlocked) {
                    hintDiv.innerHTML = `<div>HINT #${hint.index + 1} (Unlocked):</div><div class="hint-text">${hint.text}</div>`;
                } else {
                    hintDiv.innerHTML = `
                        <button type="button" class="hint-btn" onclick="unlockChallengeHint('${id}', ${hint.index}, this)">
                            UNLOCK HINT #${hint.index + 1} (-${hint.point_deduction} PTS)
                        </button>
                    `;
                }
                hintsContainer.appendChild(hintDiv);
            });

            overlay.style.display = 'flex';
        });
    });
    
    const closeBtn = document.getElementById('modal-close-btn');
    if (closeBtn) {
        closeBtn.addEventListener('click', () => {
            overlay.style.display = 'none';
        });
    }
    
    overlay.addEventListener('click', (e) => {
        if (e.target === overlay) {
            overlay.style.display = 'none';
        }
    });

    // Handle AJAX Flag Submit
    const submitForm = document.getElementById('modal-submit-form');
    if (submitForm) {
        submitForm.addEventListener('submit', (e) => {
            e.preventDefault();
            const id = document.getElementById('modal-challenge-id').value;
            const flag = document.getElementById('modal-flag-input').value.trim();
            const feedback = document.getElementById('modal-feedback');
            const submitBtn = document.getElementById('modal-submit-btn');
            const flagInput = document.getElementById('modal-flag-input');

            if (!flag) {
                feedback.innerHTML = `<div class="alert alert-danger" style="margin: 10px 0 0 0; padding: 8px 12px;">Flag cannot be empty.</div>`;
                return;
            }

            feedback.innerHTML = `<div class="alert alert-info" style="margin: 10px 0 0 0; padding: 8px 12px;">Verifying credentials...</div>`;
            submitBtn.disabled = true;

            const formData = new FormData();
            formData.append('flag', flag);

            fetch(`/challenges/${id}/submit`, {
                method: 'POST',
                body: formData
            })
            .then(res => res.json())
            .then(data => {
                if (data.status === 'correct') {
                    feedback.innerHTML = `<div class="alert alert-success" style="margin: 10px 0 0 0; padding: 8px 12px;">${data.message}</div>`;
                    submitBtn.className = "btn-terminal btn-disabled";
                    flagInput.disabled = true;
                    
                    // Mark as solved in the UI card dataset
                    const card = document.querySelector(`.challenge-card[data-id="${id}"]`);
                    if (card) {
                        card.dataset.solved = 'true';
                        card.classList.add('solved');
                        // Add solved ribbon if not present
                        if (!card.querySelector('.solved-ribbon')) {
                            const ribbon = document.createElement('div');
                            ribbon.className = 'solved-ribbon';
                            ribbon.innerText = 'SOLVED';
                            card.appendChild(ribbon);
                        }
                    }
                    
                    // Update score if shown in navbar or header
                    setTimeout(() => {
                        window.location.reload();
                    }, 1200);
                } else if (data.status === 'already_solved') {
                    feedback.innerHTML = `<div class="alert alert-warning" style="margin: 10px 0 0 0; padding: 8px 12px;">${data.message}</div>`;
                    submitBtn.disabled = false;
                } else if (data.status === 'rate_limited') {
                    feedback.innerHTML = `<div class="alert alert-danger" style="margin: 10px 0 0 0; padding: 8px 12px;">${data.message}</div>`;
                    flagInput.disabled = true;
                } else {
                    feedback.innerHTML = `<div class="alert alert-danger" style="margin: 10px 0 0 0; padding: 8px 12px;">${data.message}</div>`;
                    submitBtn.disabled = false;
                }
            })
            .catch(err => {
                feedback.innerHTML = `<div class="alert alert-danger" style="margin: 10px 0 0 0; padding: 8px 12px;">Transmission error. Try again.</div>`;
                submitBtn.disabled = false;
            });
        });
    }
}

// Global Hint Unlock API Call (bound dynamically to elements inside modal)
window.unlockChallengeHint = function(challengeId, hintIndex, buttonElement) {
    if (!confirm("Are you sure you want to unlock this hint? The point deduction will be subtracted from your total score.")) {
        return;
    }

    const itemContainer = buttonElement.parentElement;
    itemContainer.innerHTML = `<span style="color:#ffb627">Decrypting key bytes...</span>`;

    fetch(`/challenges/${challengeId}/hint/${hintIndex}`, {
        method: 'POST'
    })
    .then(res => res.json())
    .then(data => {
        if (data.status === 'unlocked' || data.status === 'already_unlocked') {
            itemContainer.innerHTML = `<div>HINT #${hintIndex + 1} (Unlocked):</div><div class="hint-text">${data.hint_text}</div>`;
            
            // Update the challenge card's dataset to reflect the hint is unlocked
            const card = document.querySelector(`.challenge-card[data-id="${challengeId}"]`);
            if (card) {
                const hints = JSON.parse(card.dataset.hints);
                hints[hintIndex].unlocked = true;
                hints[hintIndex].text = data.hint_text;
                card.dataset.hints = JSON.stringify(hints);
            }
            
            // Reload page if score needs to update in main view
            if (data.new_score !== undefined) {
                setTimeout(() => {
                    window.location.reload();
                }, 1000);
            }
        } else {
            alert(data.message || "Failed to unlock hint.");
            window.location.reload();
        }
    })
    .catch(err => {
        alert("Hint transmission failed.");
        window.location.reload();
    });
};

// 5. Pre-login Hold-to-Unlock Interaction
function initLockReveal() {
    const lockScreen = document.getElementById('lock-screen');
    const loginPanel = document.getElementById('login-panel');
    const statusText = document.getElementById('lock-status-text');
    const instructionEl = document.getElementById('lock-instruction');
    const progressRing = document.getElementById('progress-ring');
    const crtScanline = document.querySelector('.crt-scanline');

    if (!lockScreen || !loginPanel || !progressRing) return;

    // Confirm locked state on body when JS executes
    document.body.classList.add('locked-state-active');

    const CIRCUMFERENCE = 276.46; // 2 * PI * 44
    const HOLD_DURATION = 2500;   // Exactly 2.5 seconds
    let isHolding = false;
    let isUnlocked = false;
    let holdStartTime = 0;
    let holdAnimFrame = null;
    let abortTimeout = null;

    const wait = (ms) => new Promise(resolve => setTimeout(resolve, ms));

    function isReducedMotion() {
        try {
            const query = window.matchMedia('(prefers-reduced-motion: reduce)');
            return Boolean(query && query.media !== 'not all' && query.matches === true);
        } catch (e) {
            return false;
        }
    }

    // Instant unlock bypass for users with genuine prefers-reduced-motion
    function instantUnlock() {
        if (isUnlocked) return;
        isUnlocked = true;
        isHolding = false;
        if (holdAnimFrame) cancelAnimationFrame(holdAnimFrame);

        const overlay = document.getElementById('packet-overlay');
        if (overlay) overlay.style.display = 'none';

        lockScreen.style.display = 'none';
        lockScreen.style.visibility = 'hidden';
        document.body.classList.remove('locked-state-active');
        document.body.classList.add('lock-revealed');

        const usernameInput = document.getElementById('login_id') || document.getElementById('username');
        if (usernameInput) usernameInput.focus();
    }

    // Start 2.5s hold fill
    function startHold() {
        if (isUnlocked || isHolding) return;
        isHolding = true;

        clearTimeout(abortTimeout);
        if (instructionEl) {
            instructionEl.innerText = 'Press and hold to authenticate';
            instructionEl.classList.remove('instruction-abort');
        }

        progressRing.classList.remove('draining', 'flash-complete');
        lockScreen.classList.add('holding');
        holdStartTime = performance.now();

        function step(now) {
            if (!isHolding) return;
            const elapsed = now - holdStartTime;
            const progress = Math.min(elapsed / HOLD_DURATION, 1.0);

            // Update circular progress ring
            const offset = CIRCUMFERENCE * (1 - progress);
            progressRing.style.strokeDashoffset = offset.toFixed(2);

            // Update lock strain intensity (0 to 1)
            lockScreen.style.setProperty('--hold-intensity', progress.toFixed(3));

            if (progress >= 1.0) {
                // Completed full 2.5s hold!
                triggerUnlockSequence();
            } else {
                holdAnimFrame = requestAnimationFrame(step);
            }
        }

        holdAnimFrame = requestAnimationFrame(step);
    }

    // Abort early release: fast drain back to 0% and flash abort warning
    function abortHold() {
        if (!isHolding || isUnlocked) return;
        isHolding = false;
        if (holdAnimFrame) cancelAnimationFrame(holdAnimFrame);

        lockScreen.classList.remove('holding');
        lockScreen.style.setProperty('--hold-intensity', '0');

        // Fast drain progress ring back to 0% (~400ms)
        progressRing.classList.add('draining');
        progressRing.style.strokeDashoffset = CIRCUMFERENCE.toString();
        setTimeout(() => {
            progressRing.classList.remove('draining');
        }, 400);

        // Flash instruction text abort message
        if (instructionEl) {
            clearTimeout(abortTimeout);
            instructionEl.innerText = 'root@cbi:~$ ERR: hold released \u2014 authentication aborted';
            instructionEl.classList.add('instruction-abort');

            abortTimeout = setTimeout(() => {
                instructionEl.innerText = 'Press and hold to authenticate';
                instructionEl.classList.remove('instruction-abort');
            }, 1200);
        }
    }

    // ── Emergency fallback: force-show form after 6s total if anything hangs ──
    // Started the moment unlock sequence begins; cancelled if sequence completes normally.
    let emergencyTimer = null;
    function armEmergencyFallback() {
        emergencyTimer = setTimeout(() => {
            console.warn('[Auth Lock] EMERGENCY FALLBACK: animation sequence did not complete within 6s. Force-showing login form.');
            forceShowForm();
        }, 6000);
    }
    function disarmEmergencyFallback() {
        if (emergencyTimer) { clearTimeout(emergencyTimer); emergencyTimer = null; }
    }

    // Force-reveal form immediately (safe to call from any state)
    function forceShowForm() {
        try {
            const overlay = document.getElementById('packet-overlay');
            if (overlay) overlay.style.display = 'none';
            lockScreen.style.display = 'none';
            lockScreen.style.visibility = 'hidden';
            document.body.classList.remove('locked-state-active');
            document.body.classList.add('lock-revealed');
            loginPanel.style.opacity = '1';
            loginPanel.style.visibility = 'visible';
            loginPanel.style.pointerEvents = 'auto';
            loginPanel.classList.remove('decrypt-mode', 'hud-drawing');
            // Unhide any staggered-hidden fields
            ['group-username','group-password','submit-btn','register-link'].forEach(id => {
                const el = document.getElementById(id) || loginPanel.querySelector('#' + id);
                if (el) el.classList.remove('hud-field-hidden');
            });
            // Restore final text values directly (skip scramble)
            const userLabel = document.getElementById('label-username') || loginPanel.querySelector('label[for="login_id"]');
            const userInput = document.getElementById('login_id') || document.getElementById('username');
            const passLabel = document.getElementById('label-password');
            const passInput = document.getElementById('password');
            const submitBtn = document.getElementById('submit-btn');
            const registerLink = document.getElementById('register-link');
            const headerTitle = loginPanel.querySelector('.glow-title');
            if (headerTitle) headerTitle.textContent = 'ACCESS_POINT.EXE';
            if (userLabel)   userLabel.textContent = 'LOGIN ID';
            if (userInput)   userInput.placeholder = 'Enter Login ID...';
            if (passLabel)   passLabel.textContent = 'PASS_CODE';
            if (passInput)   passInput.placeholder = '••••••••';
            if (submitBtn)   submitBtn.textContent = 'ESTABLISH CONNECTION';
            if (registerLink) registerLink.textContent = 'REGISTER_TEAM.SH';
            if (userInput) { userInput.style.visibility = 'visible'; userInput.focus(); }
        } catch (err) {
            console.error('[Auth Lock] forceShowForm error:', err);
        }
    }

    // Wrap any promise with a max-duration timeout so no step can hang forever
    function withTimeout(promise, ms, label) {
        return Promise.race([
            promise,
            new Promise(resolve => setTimeout(() => {
                console.warn('[Auth Lock] Step timeout (' + ms + 'ms): ' + label + ' — continuing.');
                resolve();
            }, ms))
        ]);
    }

    // Sequentially awaited unlock sequence once 2.5s hold completes
    async function triggerUnlockSequence() {
        if (!isHolding && !isUnlocked) return;
        isHolding = false;
        isUnlocked = true;
        if (holdAnimFrame) cancelAnimationFrame(holdAnimFrame);

        lockScreen.classList.remove('holding');
        progressRing.style.strokeDashoffset = '0';

        const reduced = isReducedMotion();
        console.log('[Auth Lock] 2.5s hold complete. Playing unlock sequence. prefers-reduced-motion:', reduced);

        // Arm 6-second total emergency fallback immediately
        armEmergencyFallback();

        try {
            // a. Progress ring flash & shackle unlock (~400ms)
            progressRing.classList.add('flash-complete');
            lockScreen.classList.add('unlocked');
            await withTimeout(wait(400), 600, 'shackle unlock');

            // b. CRT scanline flicker (~250ms)
            if (crtScanline) crtScanline.classList.add('crt-flash-burst');
            await withTimeout(wait(250), 400, 'scanline flicker');
            if (crtScanline) crtScanline.classList.remove('crt-flash-burst');

            // c. "ACCESS GRANTED — loading authentication module..." typewriter
            // FIX Bug A: exact string with correct casing, spaces, em-dash
            const grantedText = 'ACCESS GRANTED \u2014 loading authentication module...';
            await withTimeout(typewritePromise(statusText, grantedText, 12), 1200, 'typewriter');
            await withTimeout(wait(100), 200, 'post-typewriter pause');

            // d. Data packet travel + expand + decrypt reveal
            await withTimeout(dataPacketAndDecryptionSequence(), 5000, 'packet+decrypt sequence');
        } catch (err) {
            console.error('[Auth Lock] Unlock sequence error:', err);
            forceShowForm();
        } finally {
            disarmEmergencyFallback();
        }
    }

    // Sequence: Glowing Data Packet Travel across network nodes, expanding into form at center
    async function dataPacketAndDecryptionSequence() {
        if (isReducedMotion()) {
            instantUnlock();
            return;
        }

        // FIX Bug B: Read loginPanel's ACTUAL on-screen position fresh at animation time,
        // NOT from cached/stale values. On mobile, loginPanel may not be at viewport center
        // due to flex layout + address bar height changes.
        // Also: loginPanel may be hidden (opacity 0) but IS in layout flow, so
        // getBoundingClientRect() gives the real coordinates.
        const panelRect = loginPanel.getBoundingClientRect();

        // If rect is degenerate (panel not in flow or zero-sized), fall back to viewport center
        const hasValidRect = panelRect.width > 10 && panelRect.height > 10;

        // Use dvh-safe viewport height: visualViewport if available (accounts for mobile address bar),
        // otherwise window.innerHeight.
        const vw = window.visualViewport ? window.visualViewport.width  : window.innerWidth;
        const vh = window.visualViewport ? window.visualViewport.height : window.innerHeight;

        const lockRect = lockScreen.getBoundingClientRect();
        const startX = lockRect.left + lockRect.width  / 2;
        const startY = lockRect.top  + lockRect.height * 0.35;

        // Target = center of the actual loginPanel rect (fresh), clamped to visible viewport
        const endX = hasValidRect
            ? Math.max(10, Math.min(vw - 10, panelRect.left + panelRect.width  / 2))
            : vw / 2;
        const endY = hasValidRect
            ? Math.max(10, Math.min(vh - 10, panelRect.top  + panelRect.height / 2))
            : vh / 2;

        // Panel dimensions: use rect values if valid; fall back to reasonable mobile defaults
        const targetWidth  = hasValidRect ? Math.min(panelRect.width,  vw * 0.92) : Math.min(450, vw * 0.92);
        const targetHeight = hasValidRect ? Math.min(panelRect.height, vh * 0.90) : 420;

        console.log('[Auth Lock] Packet target → endX:', endX, 'endY:', endY,
                    'tw:', targetWidth, 'th:', targetHeight,
                    'panelRect valid:', hasValidRect, 'vw:', vw, 'vh:', vh);

        // Dissolve the lock screen text & icon
        lockScreen.classList.add('fade-out');

        // Animate Data Packet Travel + expand at center
        await withTimeout(
            animatePacketTravel(startX, startY, endX, endY, targetWidth, targetHeight),
            4000, 'packet travel'
        );

        // Lock screen is permanently hidden now
        lockScreen.style.display = 'none';
        lockScreen.style.visibility = 'hidden';

        // 3. Form is established — execute HUD border draw-on + staggered decrypt sequence
        loginPanel.classList.add('decrypt-mode');
        loginPanel.style.pointerEvents = 'none';

        const userGroup    = document.getElementById('group-username')    || loginPanel.querySelector('.form-group:nth-of-type(1)');
        const userLabel    = document.getElementById('label-username')     || loginPanel.querySelector('label[for="login_id"], label[for="username"]');
        const userInput    = document.getElementById('login_id')           || document.getElementById('username');
        const passGroup    = document.getElementById('group-password')    || loginPanel.querySelector('.form-group:nth-of-type(2)');
        const passLabel    = document.getElementById('label-password')     || loginPanel.querySelector('label[for="password"]');
        const passInput    = document.getElementById('password');
        const submitBtn    = document.getElementById('submit-btn');
        const registerLink = document.getElementById('register-link')      || loginPanel.querySelector('a[href*="register"]');
        const headerTitle  = loginPanel.querySelector('.glow-title');

        // Initially hide input rows for staggered entrance
        if (userGroup)    userGroup.classList.add('hud-field-hidden');
        if (passGroup)    passGroup.classList.add('hud-field-hidden');
        if (submitBtn)    submitBtn.classList.add('hud-field-hidden');
        if (registerLink) registerLink.classList.add('hud-field-hidden');

        // Trigger HUD scanner border SVG draw-on (~300ms)
        loginPanel.classList.add('hud-drawing');
        if (headerTitle) {
            headerTitle.style.visibility = 'visible';
            decryptText(headerTitle, 'ACCESS_POINT.EXE', 200);
        }
        await withTimeout(wait(300), 500, 'HUD border draw');

        // Step A: Login ID Field
        if (userGroup) userGroup.classList.remove('hud-field-hidden');
        const p1 = withTimeout(decryptText(userLabel, 'LOGIN ID', 180),          600, 'decrypt label');
        const p2 = withTimeout(decryptText(userInput, 'Enter Login ID...', 180, true), 600, 'decrypt input');
        await withTimeout(wait(150), 250, 'stagger A');

        // Step B: Password Field
        if (passGroup) passGroup.classList.remove('hud-field-hidden');
        const p3 = withTimeout(decryptText(passLabel, 'PASS_CODE', 180),         600, 'decrypt passLabel');
        const p4 = withTimeout(decryptText(passInput, '••••••••', 180, true),    600, 'decrypt passInput');
        await withTimeout(wait(150), 250, 'stagger B');

        // Step C: Submit Button & Registration Link
        if (submitBtn)    submitBtn.classList.remove('hud-field-hidden');
        if (registerLink) registerLink.classList.remove('hud-field-hidden');
        const p5 = withTimeout(decryptText(submitBtn,    'ESTABLISH CONNECTION', 180), 600, 'decrypt submitBtn');
        const p6 = registerLink
            ? withTimeout(decryptText(registerLink, 'REGISTER_TEAM.SH', 180),    600, 'decrypt registerLink')
            : Promise.resolve();

        await Promise.all([p1, p2, p3, p4, p5, p6]);
        await withTimeout(wait(100), 300, 'post-decrypt pause');

        // Subtle cyber glitch flourish (~120ms)
        loginPanel.classList.add('panel-glitch');
        await withTimeout(wait(120), 300, 'glitch');
        loginPanel.classList.remove('panel-glitch');

        // Form finalized and fully interactive
        document.body.classList.remove('locked-state-active');
        document.body.classList.add('lock-revealed');
        loginPanel.classList.remove('decrypt-mode', 'hud-drawing');
        loginPanel.style.pointerEvents = 'auto';

        if (userInput) userInput.focus();
    }

    // Mouse Listeners
    lockScreen.addEventListener('mousedown', (e) => {
        if (e.button !== 0 || isUnlocked) return;
        startHold();
    });

    window.addEventListener('mouseup', () => {
        if (isHolding && !isUnlocked) {
            abortHold();
        }
    });

    lockScreen.addEventListener('mouseleave', () => {
        if (isHolding && !isUnlocked) {
            abortHold();
        }
    });

    // Touch Listeners
    lockScreen.addEventListener('touchstart', (e) => {
        if (isUnlocked) return;
        e.preventDefault();
        startHold();
    }, { passive: false });

    window.addEventListener('touchend', () => {
        if (isHolding && !isUnlocked) {
            abortHold();
        }
    });

    window.addEventListener('touchcancel', () => {
        if (isHolding && !isUnlocked) {
            abortHold();
        }
    });

    // Prevent default context menu on long-press
    lockScreen.addEventListener('contextmenu', (e) => {
        e.preventDefault();
    });

    // Keyboard Listeners (Enter / Space hold)
    lockScreen.addEventListener('keydown', (e) => {
        if (e.key === 'Enter' || e.key === ' ' || e.code === 'Space') {
            e.preventDefault();
            if (e.repeat || isUnlocked) return;

            // Accessibility: If user genuinely has reduced motion enabled and hits Enter/Space
            if (isReducedMotion()) {
                instantUnlock();
                return;
            }
            startHold();
        }
    });

    lockScreen.addEventListener('keyup', (e) => {
        if (e.key === 'Enter' || e.key === ' ' || e.code === 'Space') {
            e.preventDefault();
            if (isHolding && !isUnlocked) {
                abortHold();
            }
        }
    });

    // Click handler ONLY for reduced motion instant unlock
    lockScreen.addEventListener('click', () => {
        if (isUnlocked || isHolding) return;
        if (isReducedMotion()) {
            instantUnlock();
        }
    });
}

// Reusable Promise-based typewriter helper ensuring strict sequencing
// FIX Bug A: use a <span> accumulator instead of innerText += to prevent
// whitespace/em-dash stripping by the browser's innerText normalization.
function typewritePromise(el, text, speed = 12) {
    return new Promise((resolve) => {
        if (!el) { resolve(); return; }

        // Clear element safely without touching innerText getter
        while (el.firstChild) el.removeChild(el.firstChild);
        el.style.visibility = 'visible';

        // Build chars in a plain JS string, flush to textContent at each step
        // textContent never strips whitespace, em-dashes, or any codepoints.
        let built = '';
        let idx = 0;

        // Safety net: resolve after (text.length * speed) + 500ms regardless
        const safetyMs = text.length * speed + 500;
        const safetyTimer = setTimeout(() => { el.textContent = text; resolve(); }, safetyMs);

        function step() {
            if (idx < text.length) {
                built += text[idx];
                el.textContent = built;   // textContent preserves every character
                idx++;
                setTimeout(step, speed);
            } else {
                clearTimeout(safetyTimer);
                el.textContent = text;    // ensure exact final string
                resolve();
            }
        }
        step();
    });
}

// Reusable character-scramble terminal decryption effect
function decryptText(el, finalText, duration = 180, isPlaceholder = false) {
    return new Promise((resolve) => {
        if (!el) {
            resolve();
            return;
        }
        // Accessibility Tradeoff Note:
        // The character scramble is a purely cosmetic, short-lived (~180ms) visual decryption effect.
        // aria-live="off" on labels ensures screen readers are not disrupted by rapid character changes,
        // and the element's DOM value is finalized to the exact semantic finalText upon resolution.
        const chars = '!<>-_\/[]{}—=+*^?#________';
        const length = finalText.length;
        const startTime = performance.now();

        function frame(now) {
            const elapsed = now - startTime;
            const progress = Math.min(elapsed / duration, 1.0);
            const lockIndex = Math.floor(progress * length);

            let result = '';
            for (let i = 0; i < length; i++) {
                if (finalText[i] === ' ') {
                    result += ' ';
                } else if (i < lockIndex) {
                    result += finalText[i];
                } else {
                    result += chars[Math.floor(Math.random() * chars.length)];
                }
            }

            if (isPlaceholder) {
                el.placeholder = result;
            } else {
                el.innerText = result;
            }

            if (progress < 1.0) {
                requestAnimationFrame(frame);
            } else {
                if (isPlaceholder) {
                    el.placeholder = finalText;
                } else {
                    el.innerText = finalText;
                }
                resolve();
            }
        }

        requestAnimationFrame(frame);
    });
}

// Data Packet Travel & Expand Animation
function animatePacketTravel(startX, startY, endX, endY, targetWidth, targetHeight) {
    return new Promise((resolve) => {
        const overlay = document.getElementById('packet-overlay');
        const packet  = document.getElementById('data-packet');
        const canvas  = document.getElementById('packet-trail-canvas');

        if (!overlay || !packet || !canvas) { resolve(); return; }

        // FIX Bug B: use visualViewport for accurate mobile dimensions (excludes address bar)
        const w = window.visualViewport ? window.visualViewport.width  : window.innerWidth;
        const h = window.visualViewport ? window.visualViewport.height : window.innerHeight;

        canvas.width  = w;
        canvas.height = h;
        const ctx = canvas.getContext('2d');

        overlay.style.display = 'block';

        // FIX Bug B: Waypoints clamped with margin so the packet stays on-screen on
        // any mobile viewport. Using actual w/h (not window.innerWidth/Height).
        const margin = 60;
        const waypoints = [
            { x: startX, y: startY },
            { x: Math.min(w * 0.82, w - margin), y: Math.max(h * 0.20, margin) },
            { x: Math.max(w * 0.20, margin),      y: Math.min(h * 0.78, h - margin) },
            { x: endX, y: endY }
        ];

        const TRAVEL_TIME = 2500; // 2.5s total travel (slow, cinematic glide)
        const trail = [];
        const pings = [];
        const pingedWaypoints = new Set();
        const startTime = performance.now();

        // Smoother per-segment easing: cubic-bezier(0.45, 0, 0.55, 1)
        // Solves x(u) numerically then evaluates y(u) for a gentle plateau at each waypoint
        function cubicBezierEase(t) {
            // Control points: P1=(0.45,0), P2=(0.55,1)
            let u = t;
            for (let i = 0; i < 8; i++) {
                const xu = 3 * (1 - u) * (1 - u) * u * 0.45 + 3 * (1 - u) * u * u * 0.55 + u * u * u - t;
                const dxu = 3 * (1 - u) * (1 - u) * 0.45 + 6 * (1 - u) * u * (0.55 - 0.45) + 3 * u * u * (1 - 0.55);
                if (Math.abs(xu) < 1e-6) break;
                u -= xu / (dxu || 1e-6);
            }
            u = Math.max(0, Math.min(1, u));
            return 3 * (1 - u) * u * u + u * u * u; // y(u) with P2y=1
        }

        function frame(now) {
            const totalElapsed = now - startTime;
            const overallT = Math.min(totalElapsed / TRAVEL_TIME, 1.0);

            // Interpolate along waypoints
            const segmentFloat = overallT * (waypoints.length - 1);
            const segmentIdx = Math.min(Math.floor(segmentFloat), waypoints.length - 2);
            const segmentT = segmentFloat - segmentIdx;
            const easedT = cubicBezierEase(segmentT);

            const pA = waypoints[segmentIdx];
            const pB = waypoints[segmentIdx + 1];

            const currentX = pA.x + (pB.x - pA.x) * easedT;
            const currentY = pA.y + (pB.y - pA.y) * easedT;

            // Trigger node ping when nearing waypoint 1 or 2
            if (segmentIdx > 0 && !pingedWaypoints.has(segmentIdx)) {
                pingedWaypoints.add(segmentIdx);
                pings.push({
                    x: waypoints[segmentIdx].x,
                    y: waypoints[segmentIdx].y,
                    radius: 4,
                    maxRadius: 28,
                    born: now
                });
            }

            // Record trail coordinates
            trail.push({ x: currentX, y: currentY, time: now });

            // Position packet element
            packet.style.left = currentX + 'px';
            packet.style.top = currentY + 'px';

            // Clear and render canvas
            ctx.clearRect(0, 0, w, h);

            // 1. Draw node pings
            for (let i = pings.length - 1; i >= 0; i--) {
                const p = pings[i];
                const age = now - p.born;
                if (age > 450) {
                    pings.splice(i, 1);
                    continue;
                }
                const progress = age / 450;
                const r = p.radius + (p.maxRadius - p.radius) * progress;
                const a = 1.0 - progress;

                ctx.save();
                ctx.beginPath();
                ctx.arc(p.x, p.y, r, 0, Math.PI * 2);
                ctx.strokeStyle = `rgba(45, 212, 255, ${a * 0.8})`;
                ctx.lineWidth = 1.5;
                ctx.shadowColor = '#2dd4ff';
                ctx.shadowBlur = 8;
                ctx.stroke();

                ctx.beginPath();
                ctx.arc(p.x, p.y, 3, 0, Math.PI * 2);
                ctx.fillStyle = `rgba(255, 255, 255, ${a})`;
                ctx.shadowBlur = 12;
                ctx.fill();
                ctx.restore();
            }

            // Draw glowing fading trail — lifespan 550ms to match slower packet speed
            while (trail.length > 0 && now - trail[0].time > 550) {
                trail.shift();
            }

            if (trail.length > 1) {
                for (let i = 1; i < trail.length; i++) {
                    const ptA = trail[i - 1];
                    const ptB = trail[i];
                    const age = now - ptB.time;
                    const trailAlpha = Math.max(0, 1 - age / 550);

                    ctx.save();
                    ctx.beginPath();
                    ctx.moveTo(ptA.x, ptA.y);
                    ctx.lineTo(ptB.x, ptB.y);
                    ctx.strokeStyle = `rgba(45, 212, 255, ${trailAlpha * 0.85})`;
                    ctx.lineWidth = Math.max(1, 4 * (i / trail.length));
                    ctx.shadowColor = '#2dd4ff';
                    ctx.shadowBlur = 10;
                    ctx.lineCap = 'round';
                    ctx.stroke();
                    ctx.restore();
                }
            }

            if (overallT < 1.0) {
                requestAnimationFrame(frame);
            } else {
                // Packet arrived at center!
                ctx.clearRect(0, 0, w, h);
                // Rapidly expand packet to login form dimensions (~200ms)
                packet.classList.add('expanding');
                packet.style.transform = 'translate(-50%, -50%) rotate(0deg)';
                packet.style.width = targetWidth + 'px';
                packet.style.height = targetHeight + 'px';
                packet.style.background = 'rgba(14, 20, 32, 0.94)';
                packet.style.borderRadius = '4px';
                packet.style.boxShadow = '0 0 35px rgba(45, 212, 255, 0.15)';
                packet.style.border = '1px solid rgba(45, 212, 255, 0.3)';

                setTimeout(() => {
                    overlay.style.display = 'none';
                    packet.classList.remove('expanding');
                    // Reset packet styles
                    packet.style.width = '';
                    packet.style.height = '';
                    packet.style.background = '';
                    packet.style.borderRadius = '';
                    packet.style.boxShadow = '';
                    packet.style.border = '';
                    packet.style.transform = '';
                    resolve();
                }, 200);
            }
        }

        requestAnimationFrame(frame);
    });
}
