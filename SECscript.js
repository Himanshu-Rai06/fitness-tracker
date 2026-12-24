// SECscript.js — shared logic for all pages

// ----- Load & Save State -----
const DEFAULT_STATE = {
    stepsToday: 4876,
    caloriesToday: 320,
    workoutMinutes: 25,

    goals: {
        stepsGoal: 10000,
        runningGoal: 2,
        runningCompleted: 0.2,
        caloriesGoal: 2000
    },

    profile: {
        name: "Rohan Singh",
        weight: "73 kg",
        height: "1.78 m",
        avatarDataUrl: null
    },

    history: []
};

function loadState() {
    try {
        const raw = localStorage.getItem("fitnessState");
        if (!raw) return structuredClone(DEFAULT_STATE);

        const loaded = JSON.parse(raw);

        return {
            ...DEFAULT_STATE,
            ...loaded,
            goals: { ...DEFAULT_STATE.goals, ...loaded.goals },
            profile: { ...DEFAULT_STATE.profile, ...loaded.profile },
            history: loaded.history || []
        };

    } catch {
        return structuredClone(DEFAULT_STATE);
    }
}

function saveState(s) {
    localStorage.setItem("fitnessState", JSON.stringify(s));
}

let state = loadState();
const qs = sel => document.querySelector(sel);
const qsa = sel => [...document.querySelectorAll(sel)];

function highlightNav() {
    const current = location.pathname.split("/").pop() || "index.html";
    qsa(".nav-link").forEach(a => {
        a.classList.toggle("active", a.getAttribute("href") === current);
    });
}

// HOME PAGE ------------------------------------------------------

function initHomePage() {
    qs(".stat-value.steps").textContent = state.stepsToday;
    qs(".stat-value.calories").textContent = state.caloriesToday;
    qs(".stat-value.time").textContent = state.workoutMinutes + " mins";

    const btn = qs(".welcome-button");
    if (btn) btn.onclick = () => location.href = "goals.html";
}

// WORKOUT HISTORY ------------------------------------------------------

function renderWorkoutHistory() {
    const box = qs("#history-list");
    if (!box) return;

    box.innerHTML = "";

    if (state.history.length === 0) {
        box.innerHTML = `<p class="empty-history">No workouts yet. Start one!</p>`;
        return;
    }

    state.history.slice().reverse().forEach(h => {
        const div = document.createElement("div");
        div.className = "history-item";
        div.innerHTML = `
            <div class="history-type">${h.type}</div>
            <div class="history-meta">${h.duration} min • ${h.calories} cal</div>
            <div class="history-time">${h.time}</div>
        `;
        box.appendChild(div);
    });
}

// GOALS PAGE + WORKOUT TIMER ------------------------------------------------------

function initGoalsPage() {
    const modal = qs("#workout-modal");
    const openBtn = qs(".add-workout-btn");
    const closeBtn = qs(".modal-close-btn");

    const selection = qs("#modal-selection-view");
    const tracker = qs("#modal-tracker-view");

    const typeEl = qs("#workout-type");
    const currentLabel = qs("#current-workout-display");

    const timerEl = qs("#modal-timer-display");
    const pauseBtn = qs("#pause-tracking-btn");
    const stopBtn = qs("#stop-tracking-btn");
    const startBtn = qs("#start-tracking-btn");

    const bar = qs("#calorie-progress-bar");
    const barLabel = qs("#calorie-goal-label");

    let timerId = null;
    let startTime = 0;
    let elapsed = 0;
    let paused = false;
    let currentType = "";

    function updateGoalsUI() {
        const p = Math.min((state.caloriesToday / state.goals.caloriesGoal) * 100, 100);
        bar.style.width = Math.floor(p) + "%";
        bar.textContent = Math.floor(p) + "%";
        barLabel.textContent = `Calories Burned: ${state.caloriesToday} / ${state.goals.caloriesGoal}`;
    }

    const format = s =>
        [Math.floor(s / 3600), Math.floor((s % 3600) / 60), s % 60]
            .map(v => String(v).padStart(2, "0")).join(":");

    function tick() {
        if (!paused) {
            elapsed = Math.floor((Date.now() - startTime) / 1000);
            timerEl.textContent = format(elapsed);
        }
    }

    function startTracking() {
        if (!typeEl.value) return alert("Select a workout type first.");

        currentType = typeEl.value;

        selection.classList.add("hidden");
        tracker.classList.remove("hidden");

        currentLabel.textContent = "Tracking: " + currentType[0].toUpperCase() + currentType.slice(1);

        elapsed = 0;
        paused = false;
        startTime = Date.now();

        timerId = setInterval(tick, 1000);
        tick();
    }

    function togglePause() {
        paused = !paused;
        pauseBtn.textContent = paused ? "Resume" : "Pause";
        if (!paused) startTime = Date.now() - elapsed * 1000;
    }

    function stopTracking() {
        clearInterval(timerId);

        const mins = Math.max(1, Math.round(elapsed / 60));
        let cal = 0, steps = 0, dist = 0;

        switch (currentType) {
            case "walking": cal = mins * 4; steps = mins * 80; break;
            case "running": cal = mins * 10; steps = mins * 150; dist = mins / 10; break;
            case "cycling": cal = mins * 8; break;
            case "weightlifting": cal = mins * 5; break;
            case "swimming": cal = mins * 9; break;
            default: cal = mins * 6;
        }

        state.caloriesToday += cal;
        state.workoutMinutes += mins;
        state.stepsToday += steps;

        if (currentType === "running") {
            state.goals.runningCompleted = Math.min(
                state.goals.runningGoal,
                state.goals.runningCompleted + dist
            );
        }

        state.history.push({
            type: currentType,
            calories: cal,
            duration: mins,
            time: new Date().toLocaleString()
        });

        saveState(state);
        updateGoalsUI();
        renderWorkoutHistory();

        alert(`Workout saved! ${mins} minutes — ${cal} calories.`);
        resetModal();
    }

    function resetModal() {
        clearInterval(timerId);
        elapsed = 0;
        paused = false;

        tracker.classList.add("hidden");
        selection.classList.remove("hidden");

        typeEl.value = "";
        timerEl.textContent = "00:00:00";
        pauseBtn.textContent = "Pause";

        modal.style.display = "none";
    }

    if (openBtn) openBtn.onclick = () => modal.style.display = "block";
    if (closeBtn) closeBtn.onclick = resetModal;

    window.onclick = e => { if (e.target === modal) resetModal(); };

    startBtn.onclick = startTracking;
    pauseBtn.onclick = togglePause;
    stopBtn.onclick = stopTracking;

    updateGoalsUI();
    renderWorkoutHistory();
}

// PROFILE PAGE ------------------------------------------------------

function initProfilePage() {
    const p = state.profile;

    const avatar = qs(".profile-avatar");
    const fileInp = qs("#avatar-input");
    const editBtn = qs(".profile-edit-btn");

    const nameEl = qs(".profile-name");
    const weightEl = qs("#weight");
    const heightEl = qs("#height");
    const bmiEl = qs("#bmi");
    const joined = qs("#joined-date");

    const editable = [nameEl, weightEl, heightEl];
    let editing = false;

    function updateBMI() {
        const w = parseFloat(p.weight);
        const h = parseFloat(p.height);
        if (!w || !h) return bmiEl.textContent = "N/A";

        const bmi = (w / (h * h)).toFixed(1);
        let cat = "Healthy";
        if (bmi < 18.5) cat = "Underweight";
        else if (bmi >= 25 && bmi < 30) cat = "Overweight";
        else if (bmi >= 30) cat = "Obese";

        bmiEl.textContent = `${bmi} (${cat})`;
    }

    function updateProfile() {
        if (p.avatarDataUrl) avatar.src = p.avatarDataUrl;
        nameEl.textContent = p.name;
        weightEl.textContent = p.weight;
        heightEl.textContent = p.height;
        joined.textContent = "Joined: " + new Date().toLocaleDateString();
        updateBMI();
    }

    avatar.onclick = () => fileInp.click();
    fileInp.onchange = e => {
        const f = e.target.files[0];
        if (!f) return;

        const reader = new FileReader();
        reader.onload = () => {
            p.avatarDataUrl = reader.result;
            avatar.src = reader.result;
            saveState(state);
        };
        reader.readAsDataURL(f);
    };

    if (editBtn) {
        editBtn.onclick = () => {
            editing = !editing;
            editBtn.textContent = editing ? "Save Profile" : "Edit Profile";

            editable.forEach(el => {
                el.contentEditable = editing;
                el.classList.toggle("editable-field", editing);
            });

            if (!editing) {
                p.name = nameEl.textContent;
                p.weight = weightEl.textContent;
                p.height = heightEl.textContent;
                saveState(state);
                updateBMI();
            }
        };
    }

    updateProfile();
}

// PAGE ROUTER ------------------------------------------------------

function run() {
    highlightNav();
    if (qs("#home")) initHomePage();
    if (qs("#goals-progress")) initGoalsPage();
    if (qs("#profile")) initProfilePage();
}

document.addEventListener("DOMContentLoaded", run);
