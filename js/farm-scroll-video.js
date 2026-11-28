const track = document.querySelector("[data-scroll-video]");
const video = track && track.querySelector("video");

if (track && video) {
    const referenceDuration = Number(track.dataset.scrollReferenceDuration);
    const referenceHeightVh = Number(track.dataset.scrollReferenceHeightVh);
    let frameRequest = null;

    function updateScrollTrackHeight() {
        if (!Number.isFinite(video.duration) || video.duration <= 0) {
            return;
        }

        if (!Number.isFinite(referenceDuration) || referenceDuration <= 0
            || !Number.isFinite(referenceHeightVh) || referenceHeightVh <= 0) {
            console.error("Scroll video requires positive reference duration and height values.");
            return;
        }

        track.style.height = `${referenceHeightVh * video.duration / referenceDuration}vh`;
    }

    function updateVideoFrame() {
        frameRequest = null;

        if (!Number.isFinite(video.duration) || video.duration <= 0) {
            return;
        }

        const scrollDistance = track.offsetHeight - window.innerHeight;
        const progress = scrollDistance > 0
            ? Math.min(1, Math.max(0, -track.getBoundingClientRect().top / scrollDistance))
            : 1;
        const lastFrameTime = Math.max(0, video.duration - 1 / 30);
        const targetTime = progress * lastFrameTime;

        if (Math.abs(video.currentTime - targetTime) >= 1 / 30) {
            video.currentTime = targetTime;
        }
    }

    function handleVideoMetadata() {
        updateScrollTrackHeight();
        scheduleVideoFrame();
    }

    function scheduleVideoFrame() {
        if (frameRequest === null) {
            frameRequest = requestAnimationFrame(updateVideoFrame);
        }
    }

    video.addEventListener("loadedmetadata", handleVideoMetadata);
    window.addEventListener("scroll", scheduleVideoFrame, { passive: true });
    window.addEventListener("resize", scheduleVideoFrame);
    scheduleVideoFrame();
}
