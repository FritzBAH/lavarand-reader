"use strict";
const el = (id) => document.getElementById(id);
const clip = el('clip');
const scrub = el('scrub');
const zoom = el('zoom').getContext('2d');
let rows = [], lamp = 46, frame = 36, speed = 1;
const pct = (n) => n == null ? '—' : (100 * n).toFixed(1) + '%';
function draw() {
    if (!rows.length || clip.readyState < 2)
        return;
    frame = Math.max(0, Math.min(96, Math.floor(clip.currentTime * 12 + .00001)));
    const t = frame - 36, col = lamp % 16, row = Math.floor(lamp / 16), data = rows[t];
    scrub.value = String(frame);
    el('clock').textContent = (t < 0 ? '−' : '+') + Math.abs(t / 12).toFixed(2) + ' s';
    el('phase').textContent = t < 0 ? 'Prior observations · unlocked' : 'Forecast locked · 96 lamps';
    el('lampNo').textContent = String(lamp + 1).padStart(3, '0');
    ['left', 'right'].forEach((id, i) => {
        const box = el(id);
        box.style.left = (i * 50 + col * 3.125) + '%';
        box.style.top = row * 100 / 6 + '%';
        zoom.drawImage(clip, i * 1280 + col * 80, row * 154, 80, 154, i * 160, 0, 160, 308);
    });
    el('mean').textContent = data ? pct(data.mean) : '—';
    el('hold').textContent = data ? pct(data.hold) : '—';
    el('gain').textContent = data ? ((data.mean >= data.hold ? '+' : '') + (100 * (data.mean - data.hold)).toFixed(1) + ' pp') : '—';
    el('local').textContent = data ? pct(data.model[lamp]) : '—';
    el('cursor')?.setAttribute('x1', String(46 + Math.max(0, t) * 7.55));
    el('cursor')?.setAttribute('x2', String(46 + Math.max(0, t) * 7.55));
    document.querySelector('.feeds>div+div b').innerHTML = '<i></i>' + (t < 0 ? 'Input' : 'Forecast');
}
function seek(n) {
    clip.pause();
    clip.currentTime = (n + .05) / 12;
}
function play() {
    if (clip.paused) {
        if (clip.ended || frame === 96)
            clip.currentTime = 0;
        clip.play().catch(() => { el('phase').textContent = 'Press play to resume'; });
    }
    else
        clip.pause();
}
function loop() { draw(); if (!clip.paused)
    requestAnimationFrame(loop); }
clip.onplay = () => { el('play').textContent = 'Ⅱ'; el('play').setAttribute('aria-label', 'Pause'); loop(); };
clip.onpause = () => { el('play').textContent = '▶'; el('play').setAttribute('aria-label', 'Play'); draw(); };
clip.onseeked = draw;
clip.onloadeddata = draw;
clip.onerror = () => { el('phase').textContent = 'Video unavailable · reload to retry'; };
el('play').onclick = play;
el('reset').onclick = () => { seek(0); play(); };
el('speed').onclick = () => {
    speed = speed === 1 ? .5 : speed === .5 ? .25 : speed === .25 ? 2 : 1;
    clip.playbackRate = speed;
    el('speed').textContent = speed + '×';
};
scrub.oninput = () => seek(Number(scrub.value));
el('next').onclick = () => { lamp = (lamp + 1) % 96; draw(); };
el('prev').onclick = () => { lamp = (lamp + 95) % 96; draw(); };
el('worst').onclick = () => {
    const values = rows[36].model.map(v => v ?? Infinity);
    lamp = values.indexOf(Math.min(...values));
    seek(72);
    draw();
};
clip.onclick = e => {
    const r = clip.getBoundingClientRect();
    lamp = Math.floor((e.clientX - r.left) * 32 / r.width) % 16 + 16 * Math.min(5, Math.floor((e.clientY - r.top) * 6 / r.height));
    draw();
};
function graph() {
    let svg = '';
    for (let i = 0; i <= 4; i++) {
        const y = 218 - i * 49;
        svg += '<path stroke="#ccd1c9" d="M46 ' + y + 'H499"/><text font-size="12" x="5" y="' + (y + 4) + '">' + i * 25 + '%</text>';
    }
    for (const key of ['mean', 'hold']) {
        const pts = rows.map((r, i) => (46 + i * 7.55) + ',' + (218 - r[key] * 196)).join(' ');
        svg += '<polyline points="' + pts + '" fill="none" stroke="' + (key === 'mean' ? '#166452' : '#a33a18') + '" stroke-width="3"/>';
    }
    el('chart').innerHTML = svg + '<line id="cursor" y1="16" y2="220" stroke="#182c29" stroke-dasharray="3 3"/>';
    for (const n of [0, 1, 2, 3, 4, 5]) {
        const b = document.createElement('button');
        b.textContent = '+' + n + 's';
        b.onclick = () => { seek(36 + n * 12); clip.scrollIntoView({ block: 'center' }); };
        el('times').append(b);
    }
    el('finding').textContent = 'At one second, motion scores ' + pct(rows[12].mean) + ' against ' + pct(rows[12].hold) + ' for a frozen image. At five seconds the frozen image wins, ' + pct(rows[60].hold) + ' to ' + pct(rows[60].mean) + '.';
}
const controls = document.querySelectorAll('.instrument button,.instrument input,.inspection button');
controls.forEach(b => b.disabled = true);
Promise.all([fetch('scores.json').then(r => r.json()), fetch('replay.mp4').then(r => r.blob())]).then(([data, video]) => {
    rows = data;
    graph();
    clip.onloadedmetadata = () => {
        seek(48);
        controls.forEach(b => b.disabled = false);
    };
    clip.src = URL.createObjectURL(video);
}).catch(() => { el('phase').textContent = 'Capture unavailable · reload to retry'; });
const phone = window.matchMedia('(max-width:760px)');
function filmLink() {
    el('movie').setAttribute('href', phone.matches ? 'vertical.mp4' : 'film.mp4');
}
phone.addEventListener('change', filmLink);
filmLink();
const distanceSlider = el('distance');
const removeLamps = el('ablate');
const wallImage = document.querySelector('.cover img');
function showBenchmark(stats) {
    const update = () => {
        const scale = Number(distanceSlider.value);
        const empty = removeLamps.getAttribute('aria-pressed') === 'true';
        const score = empty ? 100 : 100 * (1 - stats.errors / (stats.pixels * scale ** 2));
        wallImage.style.transform = 'scale(' + (empty ? 0 : 1 / scale) + ')';
        el('inflated').textContent = score.toFixed(2) + '%';
        el('factor').textContent = scale + '×';
        el('camera').textContent = empty ? '00 / NO LAMPS' : '01 / PADDED FRAME';
        el('status').textContent = empty ? 'Perfect. Facilities has been promoted.' : 'Pixel agreement · ' + stats.errors.toLocaleString('en-US') + ' wrong pixels';
        removeLamps.textContent = empty ? 'Restore all 96 lamps ↩' : 'Remove all lamps ↗';
        distanceSlider.disabled = empty;
    };
    distanceSlider.oninput = update;
    removeLamps.onclick = () => {
        removeLamps.setAttribute('aria-pressed', String(removeLamps.getAttribute('aria-pressed') !== 'true'));
        update();
    };
    el('audit').onclick = () => {
        el('audit').hidden = true;
        el('review').hidden = false;
        update();
        distanceSlider.focus({ preventScroll: true });
    };
}
fetch('benchmark.json').then(r => r.json()).then(showBenchmark);
