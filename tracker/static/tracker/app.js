const form = document.querySelector('#workout-form');
const toggle = document.querySelector('#toggle');
const stop = document.querySelector('#stop');
let saved = 0, startedAt = null;

const seconds = () => Math.floor((saved + (startedAt ? Date.now() - startedAt : 0)) / 1000);

setInterval(() => {
    const s = seconds();
    document.querySelector('#timer').textContent =
        [s / 3600, (s % 3600) / 60, s % 60]
            .map(v => String(Math.floor(v)).padStart(2, '0')).join(':');
}, 250);

toggle.onclick = () => {
    if (!form.type.reportValidity()) return;
    if (startedAt) {
        saved += Date.now() - startedAt;
        startedAt = null;
        toggle.textContent = 'Resume';
    } else {
        startedAt = Date.now();
        toggle.textContent = 'Pause';
        stop.disabled = false;
    }
};

stop.onclick = () => {
    document.querySelector('#duration').value = Math.max(1, seconds());
    stop.disabled = true;
    form.requestSubmit();
};
