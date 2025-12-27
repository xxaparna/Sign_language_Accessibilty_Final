console.log("✅ content.js loaded!");

// Function to get the video element and its source
function getVideoSource() {
    let videoElement = document.querySelector("video");

    if (!videoElement) {
        console.warn("❌ No video element found.");
        return null;
    }

    let videoSrc = videoElement.src || videoElement.currentSrc;

    if (!videoSrc) {
        // Check for <source> tags inside the <video> element
        let sourceElement = videoElement.querySelector("source");
        if (sourceElement) {
            videoSrc = sourceElement.src;
        }
    }

    if (!videoSrc) {
        console.warn("⚠️ Video element found, but no valid source detected.");
        return null;
    }

    console.log("✅ Video source detected:", videoSrc);
    return { videoElement, videoSrc };
}

// Listen for messages from popup.js
chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
    console.log("📩 Message received in content.js:", request);

    if (request.action === "fetchVideoData") {
        let videoData = getVideoSource();

        if (!videoData) {
            sendResponse({ success: false, message: "No video found or unsupported format." });
            return;
        }

        console.log("🎥 Video detected:", videoData.videoSrc);

        sendResponse({
            success: true,
            videoURL: videoData.videoSrc
        });
    }

    // New: capture/fetch the video blob and return base64 to the popup
    if (request.action === "fetchVideoBlob") {
        let videoData = getVideoSource();

        if (!videoData) {
            sendResponse({ success: false, message: "No video found" });
            return true;
        }

        const videoSrc = videoData.videoSrc;

        // Helper: convert Blob -> base64
        function blobToBase64(blob) {
            return new Promise((resolve, reject) => {
                const reader = new FileReader();
                reader.onloadend = () => resolve(reader.result.split(',')[1]);
                reader.onerror = reject;
                reader.readAsDataURL(blob);
            });
        }

        // If the src is a regular URL, try fetching it
        (async () => {
            try {
                if (videoSrc.startsWith('blob:')) {
                    // For blob: URLs, capture a short recording from the playing video using MediaRecorder
                    const stream = videoData.videoElement.captureStream();
                    const recorder = new MediaRecorder(stream);
                    const chunks = [];

                    recorder.ondataavailable = (e) => { if (e.data && e.data.size) chunks.push(e.data); };
                    recorder.start();

                    // Record a short segment (3 seconds) to get audio+video for STT/testing
                    await new Promise(r => setTimeout(r, 3000));
                    recorder.stop();

                    await new Promise(r => recorder.onstop = r);
                    const blob = new Blob(chunks, { type: chunks[0]?.type || 'video/webm' });
                    const b64 = await blobToBase64(blob);
                    sendResponse({ success: true, filename: 'captured_video.webm', content_b64: b64 });
                } else {
                    // Try fetching the resource directly
                    const resp = await fetch(videoSrc);
                    const blob = await resp.blob();
                    const b64 = await blobToBase64(blob);
                    // Derive filename from URL
                    const urlParts = videoSrc.split('/');
                    const filename = urlParts[urlParts.length - 1].split('?')[0] || 'video.mp4';
                    sendResponse({ success: true, filename, content_b64: b64 });
                }
            } catch (err) {
                console.error('Failed to fetch/capture video:', err);
                sendResponse({ success: false, message: 'Failed to fetch or capture video' });
            }
        })();

        return true; // indicate async sendResponse
    }

    return true; // Required for async sendResponse
});
