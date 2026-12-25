const form = document.querySelector('#workout-form');
const toggle = document.querySelector('#toggle');
const stop = document.querySelector('#stop');
const stage = document.querySelector('#stage');
const icons = { walking: '🚶', running: '🏃', weightlifting: '🏋️', swimming: '🏊' };
let saved = 0, startedAt = null;

const seconds = () => Math.floor((saved + (startedAt ? Date.now() - startedAt : 0)) / 1000);

setInterval(() => {
    const s = seconds();
    document.querySelector('#timer').textContent =
        [s / 3600, (s % 3600) / 60, s % 60]
            .map(v => String(Math.floor(v)).padStart(2, '0')).join(':');
}, 250);

form.type.onchange = () => {
    stage.classList.toggle('cycling', form.type.value === 'cycling');
    document.querySelector('#emoji').textContent = icons[form.type.value] || '💪';
};

toggle.onclick = () => {
    if (!form.type.reportValidity()) return;
    if (startedAt) {
        saved += Date.now() - startedAt;
        startedAt = null;
    } else {
        startedAt = Date.now();
        stop.disabled = false;
    }
    toggle.textContent = startedAt ? 'Pause' : 'Resume';
    stage.classList.toggle('active-timer', !!startedAt);
};

stop.onclick = () => {
    document.querySelector('#duration').value = Math.max(1, seconds());
    stop.disabled = true;
    form.requestSubmit();
};
