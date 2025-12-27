document.addEventListener("DOMContentLoaded", function () {
    const startButton = document.getElementById("startTranslation");
    const statusMessage = document.getElementById("status");

    if (!startButton) {
        console.error("❌ Start button not found in popup.html!");
        return;
    }

    let detectedVideoURL = null;

    // On popup open: detect video
    setTimeout(() => {
        chrome.tabs.query({ active: true, currentWindow: true }, function (tabs) {
            if (!tabs || tabs.length === 0) {
                updateStatus("❌ No active tab.", "red");
                return;
            }

            console.log("📢 Requesting video detection from content.js...");

            chrome.tabs.sendMessage(tabs[0].id, { action: "fetchVideoData" }, function (response) {
                if (chrome.runtime.lastError) {
                    console.log("⚠️ Content script error:", chrome.runtime.lastError.message);
                    updateStatus("⚠️ Refresh page and try again.", "orange");
                    return;
                }

                console.log("📩 Response from content.js:", response);

                if (response && response.success && response.videoURL) {
                    detectedVideoURL = response.videoURL;
                    console.log("✅ Video detected:", detectedVideoURL);
                    updateStatus("✅ Video detected! Click 'Start Translation'", "green");
                } else {
                    console.log("❌ No video in response");
                    updateStatus("❌ No video detected on page.", "red");
                }
            });
        });
    }, 500);

    // On button click: translate
    startButton.addEventListener("click", async function () {
        if (!detectedVideoURL) {
            updateStatus("❌ No video URL. Refresh page.", "red");
            return;
        }

        updateStatus("✅ Processing... sending to backend", "green");
        console.log("📤 Sending to backend:", detectedVideoURL);

        try {
            const res = await fetch("http://127.0.0.1:8000/translate/", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ video_url: detectedVideoURL })
            });

            if (!res.ok) {
                throw new Error(`HTTP ${res.status}`);
            }

            const data = await res.json();
            console.log("✅ Backend Response:", data);

            if (data.translation) {
                updateStatus(`✅ Translation:<br><strong>${data.translation}</strong>`, "green");
            } else {
                updateStatus("✅ Backend response received.", "green");
            }
        } catch (err) {
            console.error("❌ Request failed:", err);
            updateStatus(`❌ Error: ${err.message}`, "red");
        }
    });

    function updateStatus(message, color) {
        statusMessage.innerHTML = message;
        statusMessage.style.color = color;
    }
});
