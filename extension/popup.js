// popup.js — Sign Language Translator Extension

const API_BASE = "http://127.0.0.1:8000";

// State
let state = {
    videoDetected: false,
    videoURL: null,
    words: [],
    currentWordIndex: 0,
    currentLetterIndex: 0,
    autoPlaying: false,
    autoTimer: null,
    transcription: ""
};

// DOM refs
const statusDot = document.getElementById("statusDot");
const statusBar = document.getElementById("statusBar");
const statusText = document.getElementById("statusText");
const translateBtn = document.getElementById("translateBtn");
const transcriptionBox = document.getElementById("transcriptionBox");
const transcriptionText = document.getElementById("transcriptionText");
const aslSection = document.getElementById("aslSection");
const emptyState = document.getElementById("emptyState");
const wordCounter = document.getElementById("wordCounter");
const currentWordEl = document.getElementById("currentWord");
const wordInfo = document.getElementById("wordInfo");
const prevBtn = document.getElementById("prevBtn");
const nextBtn = document.getElementById("nextBtn");
const autoBtn = document.getElementById("autoBtn");
const letterStrip = document.getElementById("letterStrip");
const cardLetter = document.getElementById("cardLetter");
const cardWord = document.getElementById("cardWord");
const aslImage = document.getElementById("aslImage");
const imgSpinner = document.getElementById("imgSpinner");
const progressBar = document.getElementById("progressBar");

// ─── Status helpers ────────────────────────────────────────────────────────────

function setStatus(msg, type = "default") {
    const icons = { default: "👁", success: "✅", error: "❌", loading: "⏳" };
    statusText.textContent = msg;
    statusBar.className = "status-bar " + (type !== "default" ? type : "");
    statusBar.querySelector(".status-icon").textContent = icons[type] || "👁";

    statusDot.className = "status-dot";
    if (type === "success") statusDot.classList.add("active");
    if (type === "error") statusDot.classList.add("error");
}

// ─── Video detection ───────────────────────────────────────────────────────────

function detectVideo() {
    setStatus("Detecting video on page...", "loading");

    chrome.tabs.query({ active: true, currentWindow: true }, (tabs) => {
        if (!tabs || tabs.length === 0) {
            setStatus("No active tab found.", "error");
            return;
        }

        chrome.tabs.sendMessage(tabs[0].id, { action: "fetchVideoData" }, (response) => {
            if (chrome.runtime.lastError) {
                setStatus("Refresh the page and try again.", "error");
                return;
            }

            if (response && response.success && response.videoURL) {
                state.videoDetected = true;
                state.videoURL = response.videoURL;
                setStatus("Video detected! Ready to translate.", "success");
                translateBtn.disabled = false;
                emptyState.style.display = "none";
            } else {
                setStatus("No video detected on this page.", "error");
                emptyState.style.display = "block";
            }
        });
    });
}

// ─── Translation ───────────────────────────────────────────────────────────────

translateBtn.addEventListener("click", async () => {
    stopAutoPlay();
    translateBtn.disabled = true;
    setStatus("Downloading & transcribing YouTube video...", "loading");

    // Get current tab URL
    chrome.tabs.query({ active: true, currentWindow: true }, async (tabs) => {
        const currentUrl = tabs[0].url;
        const isYouTube = currentUrl.includes("youtube.com/watch");

        try {
            let endpoint, body;

            if (isYouTube) {
                endpoint = `${API_BASE}/translate-youtube/`;
                body = JSON.stringify({ youtube_url: currentUrl });
                setStatus("Downloading YouTube audio (this takes ~30s)...", "loading");
            } else {
                endpoint = `${API_BASE}/translate/`;
                body = JSON.stringify({ video_path: "temp/my_speech.mp4" });
                setStatus("Translating video...", "loading");
            }

            const res = await fetch(endpoint, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: body,
                signal: AbortSignal.timeout(180000) // 3 min timeout
            });

            if (!res.ok) {
                const err = await res.json();
                throw new Error(err.detail || `HTTP ${res.status}`);
            }

            const data = await res.json();
            handleTranslationResult(data);

        } catch (err) {
            console.error("Translation error:", err);
            setStatus(`Error: ${err.message}`, "error");
            translateBtn.disabled = false;
        }
    });
});

async function translateWithPath(videoPath) {
    setStatus("Transcribing with Whisper AI...", "loading");
    try {
        const res = await fetch(`${API_BASE}/translate/`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ video_path: videoPath })
        });

        if (!res.ok) {
            const err = await res.json();
            throw new Error(err.detail || `HTTP ${res.status}`);
        }

        const data = await res.json();
        handleTranslationResult(data);
    } catch (err) {
        console.error("Translation error:", err);
        setStatus(`Error: ${err.message}`, "error");
        translateBtn.disabled = false;
    }
}

async function translateWithURL(videoURL) {
    // For direct URL videos (not blob)
    setStatus("Transcribing...", "loading");
    try {
        const res = await fetch(`${API_BASE}/translate/`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ video_path: videoURL })
        });

        if (!res.ok) throw new Error(`HTTP ${res.status}`);
        const data = await res.json();
        handleTranslationResult(data);
    } catch (err) {
        setStatus(`Error: ${err.message}`, "error");
        translateBtn.disabled = false;
    }
}

function handleTranslationResult(data) {
    if (!data.success || !data.words || data.words.length === 0) {
        setStatus("No speech detected in video.", "error");
        translateBtn.disabled = false;
        return;
    }

    state.words = data.words;
    state.transcription = data.transcription;
    state.currentWordIndex = 0;
    state.currentLetterIndex = 0;

    // Show transcription
    transcriptionText.textContent = data.transcription;
    transcriptionBox.classList.add("visible");

    // Show ASL section
    aslSection.classList.add("visible");
    emptyState.style.display = "none";

    setStatus(`Translated ${data.word_count} word(s) successfully!`, "success");
    translateBtn.disabled = false;

    renderWord(0, 0);
    startAutoPlay();
}

// ─── Word / Letter rendering ───────────────────────────────────────────────────

function renderWord(wordIdx, letterIdx) {
    const word = state.words[wordIdx];
    if (!word) return;

    state.currentWordIndex = wordIdx;
    state.currentLetterIndex = letterIdx;

    // Update word nav
    currentWordEl.textContent = word.word.toUpperCase();
    wordInfo.textContent = `${word.letters.length} letter${word.letters.length !== 1 ? "s" : ""}`;
    wordCounter.textContent = `${wordIdx + 1} / ${state.words.length}`;

    prevBtn.disabled = wordIdx === 0 && letterIdx === 0;
    nextBtn.disabled = wordIdx === state.words.length - 1 &&
                       letterIdx === word.letters.length - 1;

    // Build letter strip
    letterStrip.innerHTML = "";
    word.letters.forEach((l, i) => {
        const chip = document.createElement("div");
        chip.className = "letter-chip" +
            (i === letterIdx ? " active" : "") +
            (i < letterIdx ? " done" : "");
        chip.textContent = l.letter;
        chip.addEventListener("click", () => {
            stopAutoPlay();
            renderWord(wordIdx, i);
        });
        letterStrip.appendChild(chip);
    });

    // Scroll active chip into view
    const activeChip = letterStrip.querySelector(".active");
    if (activeChip) activeChip.scrollIntoView({ behavior: "smooth", inline: "center", block: "nearest" });

    // Render letter image
    renderLetter(word, letterIdx);

    // Progress
    const totalLetters = state.words.reduce((s, w) => s + w.letters.length, 0);
    const doneLetters = state.words.slice(0, wordIdx).reduce((s, w) => s + w.letters.length, 0) + letterIdx + 1;
    progressBar.style.width = `${(doneLetters / totalLetters) * 100}%`;
}

function renderLetter(word, letterIdx) {
    const letter = word.letters[letterIdx];
    if (!letter) return;

    cardLetter.textContent = letter.letter;
    cardWord.textContent = word.word.toUpperCase();

    if (letter.found && letter.image_url) {
        imgSpinner.classList.add("visible");
        aslImage.style.display = "none";
        aslImage.classList.add("fade");

        const img = new Image();
        img.onload = () => {
            aslImage.src = letter.image_url;
            aslImage.style.display = "block";
            imgSpinner.classList.remove("visible");
            setTimeout(() => aslImage.classList.remove("fade"), 20);
        };
        img.onerror = () => {
            imgSpinner.classList.remove("visible");
            aslImage.style.display = "none";
            cardLetter.textContent = letter.letter + " ✗";
        };
        img.src = letter.image_url;
    } else {
        aslImage.style.display = "none";
        imgSpinner.classList.remove("visible");
        cardLetter.textContent = letter.letter + " ?";
    }
}

// ─── Navigation ────────────────────────────────────────────────────────────────

prevBtn.addEventListener("click", () => {
    stopAutoPlay();
    navigatePrev();
});

nextBtn.addEventListener("click", () => {
    stopAutoPlay();
    navigateNext();
});

function navigateNext() {
    const word = state.words[state.currentWordIndex];
    if (!word) return false;

    if (state.currentLetterIndex < word.letters.length - 1) {
        renderWord(state.currentWordIndex, state.currentLetterIndex + 1);
        return true;
    } else if (state.currentWordIndex < state.words.length - 1) {
        renderWord(state.currentWordIndex + 1, 0);
        return true;
    }
    return false;
}

function navigatePrev() {
    if (state.currentLetterIndex > 0) {
        renderWord(state.currentWordIndex, state.currentLetterIndex - 1);
    } else if (state.currentWordIndex > 0) {
        const prevWord = state.words[state.currentWordIndex - 1];
        renderWord(state.currentWordIndex - 1, prevWord.letters.length - 1);
    }
}

// ─── Auto-play ─────────────────────────────────────────────────────────────────

autoBtn.addEventListener("click", () => {
    if (state.autoPlaying) {
        stopAutoPlay();
    } else {
        startAutoPlay();
    }
});

function startAutoPlay() {
    if (state.words.length === 0) return;
    state.autoPlaying = true;
    autoBtn.classList.add("playing");
    autoBtn.textContent = "⏸";
    scheduleNext();
}

function stopAutoPlay() {
    state.autoPlaying = false;
    autoBtn.classList.remove("playing");
    autoBtn.textContent = "▶";
    if (state.autoTimer) {
        clearTimeout(state.autoTimer);
        state.autoTimer = null;
    }
}

function scheduleNext() {
    if (!state.autoPlaying) return;
    state.autoTimer = setTimeout(() => {
        const moved = navigateNext();
        if (moved) {
            scheduleNext();
        } else {
            stopAutoPlay();
        }
    }, 800); // 800ms per letter
}

// ─── Init ──────────────────────────────────────────────────────────────────────

document.addEventListener("DOMContentLoaded", () => {
    setTimeout(detectVideo, 300);
});