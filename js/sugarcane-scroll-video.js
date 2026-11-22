const track = document.querySelector("[data-scroll-video]");
const video = track && track.querySelector("video");

if (track && video) {
    let frameRequest = null;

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

    function scheduleVideoFrame() {
        if (frameRequest === null) {
            frameRequest = requestAnimationFrame(updateVideoFrame);
        }
    }

    video.addEventListener("loadedmetadata", scheduleVideoFrame);
    window.addEventListener("scroll", scheduleVideoFrame, { passive: true });
    window.addEventListener("resize", scheduleVideoFrame);
    scheduleVideoFrame();
}
